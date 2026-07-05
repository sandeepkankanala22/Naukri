"""Export download routes."""
from fastapi import APIRouter, HTTPException
from fastapi.responses import Response

from analysis.engine import analyze_jobs
from database.repository import get_jobs_for_session, get_session
from exports.exporter import build_csv_zip, build_excel, export_filename

router = APIRouter(prefix="/api/export", tags=["export"])


def _load_session_data(session_id: int):
    session = get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found.")
    jobs = get_jobs_for_session(session_id)
    if not jobs:
        raise HTTPException(status_code=404, detail="No jobs found for this session.")
    insights = analyze_jobs(jobs)
    return session, jobs, insights


@router.get("/{session_id}/excel")
def download_excel(session_id: int):
    """Download multi-sheet Excel report."""
    session, jobs, insights = _load_session_data(session_id)
    content = build_excel(session, jobs, insights)
    filename = export_filename(session["keyword"], session_id, "xlsx")
    return Response(
        content=content,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/{session_id}/csv")
def download_csv(session_id: int):
    """Download ZIP with insights.csv and jobs.csv."""
    session, jobs, insights = _load_session_data(session_id)
    content = build_csv_zip(session, jobs, insights)
    filename = export_filename(session["keyword"], session_id, "zip")
    return Response(
        content=content,
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
