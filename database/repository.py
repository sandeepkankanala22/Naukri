"""Database repository for search sessions and jobs."""
from database.db import get_connection
from scraper.models import JobRecord


def create_session(keyword: str, pages_analyzed: int) -> int:
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO search_sessions (keyword, pages_analyzed) VALUES (?, ?)",
            (keyword, pages_analyzed),
        )
        conn.commit()
        return int(cursor.lastrowid)


def save_jobs(session_id: int, jobs: list[JobRecord]) -> int:
    rows = [
        (
            session_id,
            job.title,
            job.company,
            job.experience,
            job.location,
            job.key_skills,
            job.description,
            job.posted_date,
            job.job_url,
        )
        for job in jobs
    ]
    with get_connection() as conn:
        conn.executemany(
            """
            INSERT INTO jobs (
                session_id, title, company, experience, location,
                key_skills, description, posted_date, job_url
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            rows,
        )
        conn.execute(
            "UPDATE search_sessions SET total_jobs = ? WHERE id = ?",
            (len(jobs), session_id),
        )
        conn.commit()
    return len(jobs)


def get_session(session_id: int) -> dict | None:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM search_sessions WHERE id = ?", (session_id,)
        ).fetchone()
        return dict(row) if row else None


def get_jobs_for_session(session_id: int) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM jobs WHERE session_id = ? ORDER BY id", (session_id,)
        ).fetchall()
        return [dict(row) for row in rows]
