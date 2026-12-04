# JobTrack

A job-application tracker that stores the jobs you are interested in, tracks
each one from "saved" to "offer", and (planned) uses an LLM to score postings
against your resume and draft tailored applications.

## Status

| Part | State |
| --- | --- |
| Backend API for jobs (FastAPI + SQLite) | Working, tested |
| React frontend | Planned |
| Resume upload and AI match scoring | Planned |
| AI-drafted cover letters | Planned |

## Run the backend

Requires [uv](https://docs.astral.sh/uv/).

```sh
cd backend
uv sync
uv run uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs to try the API in the browser.

## Run the tests

```sh
cd backend
uv run pytest
```

## API

| Method | Path | What it does |
| --- | --- | --- |
| POST | `/jobs` | Add a job |
| GET | `/jobs` | List jobs, newest first; `?status=applied` filters |
| GET | `/jobs/{id}` | Get one job |
| PATCH | `/jobs/{id}` | Change only the fields you send |
| DELETE | `/jobs/{id}` | Remove a job |

A job's status is one of `saved`, `applied`, `interview`, `offer`, `rejected`.

## Layout

```
backend/
  app/
    main.py      API endpoints
    db.py        SQLite connection and schema
    schemas.py   Request and response shapes
  tests/         API tests
```
