import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    """A client talking to a fresh, empty database for every test."""
    monkeypatch.setenv("JOBTRACK_DB", str(tmp_path / "test.db"))
    with TestClient(app) as test_client:
        yield test_client


def make_job(client, **overrides):
    payload = {"company": "Acme", "title": "ML Engineer", **overrides}
    response = client.post("/jobs", json=payload)
    assert response.status_code == 201
    return response.json()


def test_create_job_defaults_to_saved(client):
    job = make_job(client, url="https://example.com/job")
    assert job["id"] == 1
    assert job["company"] == "Acme"
    assert job["status"] == "saved"
    assert job["url"] == "https://example.com/job"


def test_create_job_rejects_missing_company(client):
    response = client.post("/jobs", json={"title": "ML Engineer"})
    assert response.status_code == 422


def test_create_job_rejects_unknown_status(client):
    response = client.post(
        "/jobs", json={"company": "Acme", "title": "Dev", "status": "ghosted"}
    )
    assert response.status_code == 422


def test_list_jobs_newest_first_and_filter_by_status(client):
    make_job(client, company="First")
    make_job(client, company="Second", status="applied")

    all_jobs = client.get("/jobs").json()
    assert [job["company"] for job in all_jobs] == ["Second", "First"]

    applied = client.get("/jobs", params={"status": "applied"}).json()
    assert [job["company"] for job in applied] == ["Second"]


def test_update_changes_only_sent_fields(client):
    job = make_job(client, description="Build RAG apps")
    response = client.patch(f"/jobs/{job['id']}", json={"status": "interview"})
    assert response.status_code == 200
    updated = response.json()
    assert updated["status"] == "interview"
    assert updated["description"] == "Build RAG apps"
    assert updated["company"] == "Acme"


def test_delete_job(client):
    job = make_job(client)
    assert client.delete(f"/jobs/{job['id']}").status_code == 204
    assert client.get(f"/jobs/{job['id']}").status_code == 404


def test_missing_job_returns_404(client):
    assert client.get("/jobs/999").status_code == 404
    assert client.patch("/jobs/999", json={"status": "offer"}).status_code == 404
    assert client.delete("/jobs/999").status_code == 404
