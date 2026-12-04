"""SQLite connection handling and the database schema."""

import os
import sqlite3
from pathlib import Path

DEFAULT_DB = Path(__file__).resolve().parent.parent / "jobs.db"

STATUSES = ("saved", "applied", "interview", "offer", "rejected")

SCHEMA = f"""
CREATE TABLE IF NOT EXISTS jobs (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    company     TEXT NOT NULL,
    title       TEXT NOT NULL,
    url         TEXT,
    description TEXT,
    status      TEXT NOT NULL DEFAULT 'saved'
                CHECK (status IN ({", ".join(repr(s) for s in STATUSES)})),
    created_at  TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at  TEXT NOT NULL DEFAULT (datetime('now'))
);
"""


def db_path() -> str:
    """Where the database file lives. Tests point this at a temporary file."""
    return os.environ.get("JOBTRACK_DB", str(DEFAULT_DB))


def connect() -> sqlite3.Connection:
    # FastAPI may run the dependency and the endpoint on different threads,
    # so the connection must not be tied to the thread that opened it.
    conn = sqlite3.connect(db_path(), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = connect()
    try:
        conn.executescript(SCHEMA)
        conn.commit()
    finally:
        conn.close()


def get_db():
    """FastAPI dependency: one connection per request, always closed."""
    conn = connect()
    try:
        yield conn
    finally:
        conn.close()
