"""Build CSV and Excel exports from session data."""
from __future__ import annotations

import io
import zipfile
from typing import Any

import pandas as pd


def _ranked_df(category: str, items: list[dict[str, Any]]) -> pd.DataFrame:
    rows = [
        {"category": category, "rank": i + 1, "name": item["name"], "count": item["count"]}
        for i, item in enumerate(items)
    ]
    return pd.DataFrame(rows)


def _learn_df(items: list[str]) -> pd.DataFrame:
    return pd.DataFrame(
        [{"rank": i + 1, "skill": name} for i, name in enumerate(items)]
    )


def _summary_df(session: dict, insights: dict) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"metric": "Keyword", "value": session.get("keyword", "")},
            {"metric": "Total Jobs", "value": insights.get("total_jobs", 0)},
            {"metric": "Pages Analyzed", "value": session.get("pages_analyzed", 0)},
            {"metric": "Unique Skills Found", "value": insights.get("unique_skills_count", 0)},
            {"metric": "Session Created", "value": session.get("created_at", "")},
        ]
    )


def _jobs_df(jobs: list[dict]) -> pd.DataFrame:
    columns = [
        "title",
        "company",
        "experience",
        "location",
        "key_skills",
        "posted_date",
        "job_url",
    ]
    rows = [{col: job.get(col, "") for col in columns} for job in jobs]
    return pd.DataFrame(rows, columns=columns)


def _insights_ranked_frames(insights: dict) -> list[pd.DataFrame]:
    return [
        _ranked_df("skill", insights.get("top_skills", [])),
        _ranked_df("tool", insights.get("top_tools", [])),
        _ranked_df("framework", insights.get("top_frameworks", [])),
        _ranked_df("technology", insights.get("top_technologies", [])),
        _ranked_df("cloud", insights.get("top_cloud", [])),
        _ranked_df("company", insights.get("top_companies", [])),
        _ranked_df("city", insights.get("top_cities", [])),
        _ranked_df("experience", insights.get("experience_distribution", [])),
        _ranked_df("combination", insights.get("skill_combinations", [])),
    ]


def _insights_frames(session: dict, insights: dict) -> dict[str, pd.DataFrame]:
    return {
        "Summary": _summary_df(session, insights),
        "What_To_Learn": _learn_df(insights.get("what_to_learn", [])),
        "Top_Skills": _ranked_df("skill", insights.get("top_skills", [])),
        "Top_Tools": _ranked_df("tool", insights.get("top_tools", [])),
        "Top_Frameworks": _ranked_df("framework", insights.get("top_frameworks", [])),
        "Top_Technologies": _ranked_df("technology", insights.get("top_technologies", [])),
        "Top_Cloud": _ranked_df("cloud", insights.get("top_cloud", [])),
        "Top_Companies": _ranked_df("company", insights.get("top_companies", [])),
        "Top_Cities": _ranked_df("city", insights.get("top_cities", [])),
        "Experience": _ranked_df("experience", insights.get("experience_distribution", [])),
        "Skill_Combinations": _ranked_df("combination", insights.get("skill_combinations", [])),
    }


def build_insights_csv(insights: dict) -> bytes:
    """Ranked insights table as CSV bytes."""
    learn_rows = [
        {"category": "learn", "rank": i + 1, "name": skill, "count": ""}
        for i, skill in enumerate(insights.get("what_to_learn", []))
    ]
    frames = [pd.DataFrame(learn_rows)] if learn_rows else []
    frames.extend(df for df in _insights_ranked_frames(insights) if not df.empty)
    if not frames:
        return pd.DataFrame(columns=["category", "rank", "name", "count"]).to_csv(index=False).encode("utf-8-sig")
    combined = pd.concat(frames, ignore_index=True)
    return combined.to_csv(index=False).encode("utf-8-sig")


def build_jobs_csv(jobs: list[dict]) -> bytes:
    return _jobs_df(jobs).to_csv(index=False).encode("utf-8-sig")


def build_csv_zip(session: dict, jobs: list[dict], insights: dict) -> bytes:
    """ZIP containing summary.csv, insights.csv, and jobs.csv."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("summary.csv", _summary_df(session, insights).to_csv(index=False))
        zf.writestr("insights.csv", build_insights_csv(insights))
        zf.writestr("jobs.csv", build_jobs_csv(jobs))
    buffer.seek(0)
    return buffer.read()


def build_excel(session: dict, jobs: list[dict], insights: dict) -> bytes:
    """Multi-sheet Excel workbook."""
    buffer = io.BytesIO()
    frames = _insights_frames(session, insights)
    frames["Jobs"] = _jobs_df(jobs)

    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        order = [
            "Summary",
            "What_To_Learn",
            "Top_Skills",
            "Top_Tools",
            "Top_Frameworks",
            "Top_Technologies",
            "Top_Cloud",
            "Top_Companies",
            "Top_Cities",
            "Experience",
            "Skill_Combinations",
            "Jobs",
        ]
        for sheet in order:
            df = frames.get(sheet)
            if df is not None and not df.empty:
                df.to_excel(writer, sheet_name=sheet[:31], index=False)

    buffer.seek(0)
    return buffer.read()


def export_filename(keyword: str, session_id: int, ext: str) -> str:
    safe = "".join(c if c.isalnum() else "_" for c in keyword.strip())[:30] or "export"
    return f"skill_trends_{safe}_{session_id}.{ext}"
