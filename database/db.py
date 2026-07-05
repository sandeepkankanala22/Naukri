"""SQLite database setup and connection helpers."""
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from backend.config import DATABASE_DIR, DATABASE_PATH

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS search_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    keyword TEXT NOT NULL,
    pages_analyzed INTEGER NOT NULL,
    total_jobs INTEGER DEFAULT 0,
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER NOT NULL,
    title TEXT,
    company TEXT,
    experience TEXT,
    location TEXT,
    key_skills TEXT,
    description TEXT,
    posted_date TEXT,
    job_url TEXT,
    FOREIGN KEY (session_id) REFERENCES search_sessions(id)
);

CREATE INDEX IF NOT EXISTS idx_jobs_session ON jobs(session_id);
CREATE INDEX IF NOT EXISTS idx_sessions_keyword ON search_sessions(keyword);
"""


def init_db() -> None:
    """Create database directory and tables if they do not exist."""
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)
    with get_connection() as conn:
        conn.executescript(SCHEMA_SQL)
        conn.commit()


@contextmanager
def get_connection(db_path: Path | None = None):
    """Yield a SQLite connection with row factory enabled."""
    path = db_path or DATABASE_PATH
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()
