import pytest
from fastapi.testclient import TestClient
from app.main import app
from app import security

client = TestClient(app)
KEY = {"x-api-key": "testkey"}


@pytest.fixture(autouse=True)
def setup(monkeypatch):
    monkeypatch.setenv("APP_API_KEY", "testkey")
    security.calls.clear()


def start_session():
    return client.post("/api/chat/start").json()["session_id"]


def test_start_returns_session_and_suggestions():
    r = client.post("/api/chat/start")
    assert r.status_code == 200
    assert "session_id" in r.json()
    assert len(r.json()["suggestions"]) == 6


def test_unknown_session_returns_404():
    r = client.post("/api/chat/message", json={"session_id": "fake", "message": "hi"})
    assert r.status_code == 404


def test_missing_field_returns_422():
    r = client.post("/api/chat/message", json={"message": "hi"})
    assert r.status_code == 422


def test_datasets_follow_up():
    sid = start_session()
    r = client.post("/api/chat/message", json={"session_id": sid, "message": "Show datasets"})
    assert "UCI Heart Disease" in r.json()["reply"]


def test_project_endpoint():
    r = client.get("/api/project")
    assert r.status_code == 200
    assert "title" in r.json()


def test_upload_without_key_returns_401():
    sid = start_session()
    r = client.post(
        "/api/documents/upload",
        data={"session_id": sid},
        files={"file": ("a.txt", b"hello world", "text/plain")},
    )
    assert r.status_code == 401


def test_upload_wrong_file_type_returns_400():
    sid = start_session()
    r = client.post(
        "/api/documents/upload",
        data={"session_id": sid},
        files={"file": ("a.exe", b"data", "application/octet-stream")},
        headers=KEY,
    )
    assert r.status_code == 400


def test_upload_txt_works():
    sid = start_session()
    r = client.post(
        "/api/documents/upload",
        data={"session_id": sid},
        files={"file": ("a.txt", b"Metformin is the first medicine for diabetes.", "text/plain")},
        headers=KEY,
    )
    assert r.status_code == 200
    assert r.json()["chunks"] >= 1


def test_doc_chat_before_upload_returns_400():
    sid = start_session()
    r = client.post(
        "/api/documents/chat",
        json={"session_id": sid, "question": "anything"},
        headers=KEY,
    )
    assert r.status_code == 400


def test_rate_limit_returns_429():
    codes = [client.get("/api/project").status_code for _ in range(70)]
    assert 429 in codes