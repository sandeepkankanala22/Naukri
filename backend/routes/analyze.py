"""API routes for scraping and analysis."""
import logging
from typing import Any, Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from analysis.engine import analyze_jobs
from backend.config import DEFAULT_PAGES, MAX_PAGES
from database.repository import create_session, get_jobs_for_session, get_session, save_jobs
from scraper.json_importer import extract_jobs_from_json, parse_json_payloads
from scraper.naukri_scraper import scrape_jobs

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["analyze"])


class AnalyzeRequest(BaseModel):
    keyword: str = Field(..., min_length=1, max_length=100)
    pages: int = Field(default=DEFAULT_PAGES, ge=1, le=MAX_PAGES)
    mode: Literal["auto", "manual_browser"] = "auto"


class ImportJsonRequest(BaseModel):
    keyword: str = Field(..., min_length=1, max_length=100)
    json_data: str = Field(..., min_length=10)


class AnalyzeResponse(BaseModel):
    session_id: int
    keyword: str
    pages_analyzed: int
    total_jobs: int
    message: str
    source: str
    jobs_preview: list[dict[str, Any]]
    insights: dict[str, Any]


def _build_response(
    session_id: int,
    keyword: str,
    pages: int,
    total: int,
    message: str,
    source: str,
    jobs_preview: list,
    insights: dict,
) -> AnalyzeResponse:
    return AnalyzeResponse(
        session_id=session_id,
        keyword=keyword,
        pages_analyzed=pages,
        total_jobs=total,
        message=message,
        source=source,
        jobs_preview=jobs_preview,
        insights=insights,
    )


def _insights_for_session(session_id: int) -> dict:
    jobs = get_jobs_for_session(session_id)
    return analyze_jobs(jobs)


@router.post("/analyze", response_model=AnalyzeResponse)
def analyze_keyword(payload: AnalyzeRequest):
    """Scrape Naukri for a keyword and store jobs in SQLite."""
    keyword = payload.keyword.strip()
    pages = payload.pages
    use_headless = payload.mode != "manual_browser"

    session_id = create_session(keyword, pages)

    try:
        jobs = scrape_jobs(keyword, pages, headless=use_headless)
    except Exception as exc:
        logger.exception("Scrape failed for keyword=%s mode=%s", keyword, payload.mode)
        raise HTTPException(
            status_code=502,
            detail={
                "message": str(exc),
                "fallback": "manual_browser" if payload.mode == "auto" else "paste_json",
                "hint": (
                    "Try 'Open Browser' to verify manually, or paste JSON from "
                    "DevTools → Network → jobapi/v3/search → Response."
                ),
            },
        ) from exc

    if not jobs:
        raise HTTPException(
            status_code=404,
            detail={
                "message": "No jobs collected from Naukri.",
                "fallback": "manual_browser" if payload.mode == "auto" else "paste_json",
                "hint": "Complete verification in the browser or paste API JSON below.",
            },
        )

    total = save_jobs(session_id, jobs)
    source = "scrape" if use_headless else "manual_browser"
    insights = _insights_for_session(session_id)
    return _build_response(
        session_id,
        keyword,
        pages,
        total,
        f"Successfully collected {total} jobs from Naukri.",
        source,
        [job.to_dict() for job in jobs[:5]],
        insights,
    )


@router.post("/import-json", response_model=AnalyzeResponse)
def import_json_data(payload: ImportJsonRequest):
    """Import jobs from pasted Naukri API JSON (one or more pages)."""
    keyword = payload.keyword.strip()

    try:
        jobs = extract_jobs_from_json(payload.json_data)
        page_count = len(parse_json_payloads(payload.json_data))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    session_id = create_session(keyword, max(page_count, 1))
    total = save_jobs(session_id, jobs)
    insights = _insights_for_session(session_id)

    return _build_response(
        session_id,
        keyword,
        max(page_count, 1),
        total,
        f"Imported {total} jobs from pasted JSON ({page_count} page(s)).",
        "paste_json",
        [job.to_dict() for job in jobs[:5]],
        insights,
    )


@router.get("/sessions/{session_id}")
def get_analysis_session(session_id: int):
    """Return session metadata and raw jobs (for debugging / Phase 3 input)."""
    session = get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found.")
    jobs = get_jobs_for_session(session_id)
    return {"session": session, "jobs": jobs, "total_jobs": len(jobs)}
