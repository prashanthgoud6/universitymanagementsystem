"""JobTrack API: create, list, update and delete job applications."""

import sqlite3
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, Response

from .db import get_db, init_db
from .schemas import Job, JobCreate, JobUpdate, Status


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="JobTrack", lifespan=lifespan)


def fetch_job(db: sqlite3.Connection, job_id: int) -> sqlite3.Row:
    row = db.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return row


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/jobs", response_model=Job, status_code=201)
def create_job(job: JobCreate, db: sqlite3.Connection = Depends(get_db)):
    cursor = db.execute(
        "INSERT INTO jobs (company, title, url, description, status) "
        "VALUES (?, ?, ?, ?, ?)",
        (job.company, job.title, job.url, job.description, job.status),
    )
    db.commit()
    return dict(fetch_job(db, cursor.lastrowid))


@app.get("/jobs", response_model=list[Job])
def list_jobs(
    status: Optional[Status] = None, db: sqlite3.Connection = Depends(get_db)
):
    if status is None:
        rows = db.execute("SELECT * FROM jobs ORDER BY id DESC").fetchall()
    else:
        rows = db.execute(
            "SELECT * FROM jobs WHERE status = ? ORDER BY id DESC", (status,)
        ).fetchall()
    return [dict(row) for row in rows]


@app.get("/jobs/{job_id}", response_model=Job)
def get_job(job_id: int, db: sqlite3.Connection = Depends(get_db)):
    return dict(fetch_job(db, job_id))


@app.patch("/jobs/{job_id}", response_model=Job)
def update_job(
    job_id: int, changes: JobUpdate, db: sqlite3.Connection = Depends(get_db)
):
    fetch_job(db, job_id)
    # Only the fields the client actually sent. The column names come from
    # JobUpdate, never from user input, so building the SET clause is safe.
    fields = changes.model_dump(exclude_unset=True)
    if fields:
        assignments = ", ".join(f"{column} = ?" for column in fields)
        db.execute(
            f"UPDATE jobs SET {assignments}, updated_at = datetime('now') "
            "WHERE id = ?",
            (*fields.values(), job_id),
        )
        db.commit()
    return dict(fetch_job(db, job_id))


@app.delete("/jobs/{job_id}", status_code=204)
def delete_job(job_id: int, db: sqlite3.Connection = Depends(get_db)):
    fetch_job(db, job_id)
    db.execute("DELETE FROM jobs WHERE id = ?", (job_id,))
    db.commit()
    return Response(status_code=204)
