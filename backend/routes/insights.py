"""Insights API routes."""
from fastapi import APIRouter, HTTPException

from analysis.engine import analyze_jobs
from database.repository import get_jobs_for_session, get_session

router = APIRouter(prefix="/api", tags=["insights"])


@router.get("/insights/{session_id}")
def get_insights(session_id: int):
    """Return skill trend analysis for a search session."""
    session = get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found.")

    jobs = get_jobs_for_session(session_id)
    insights = analyze_jobs(jobs)
    return {
        "session": session,
        "insights": insights,
    }
