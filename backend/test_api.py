import uuid

import pytest
from fastapi.testclient import TestClient

from app import main
from app.services import memory_store


@pytest.fixture
def client(tmp_path, monkeypatch):
    """Use an isolated SQLite database and run FastAPI startup/shutdown hooks."""
    monkeypatch.setattr(memory_store, "DB_PATH", tmp_path / "test_multi_mind.db")
    with TestClient(main.app) as test_client:
        yield test_client


def test_root_and_health_endpoints(client):
    root = client.get("/")
    health = client.get("/health")

    assert root.status_code == 200
    assert root.json()["status"] == "active"
    assert health.status_code == 200
    assert health.json()["status"] == "healthy"


def test_decision_persists_user_and_assistant_messages(client, monkeypatch):
    conversation_id = str(uuid.uuid4())

    async def fake_workflow(original_input, context, shared_evidence=None):
        return {
            "status": "completed",
            "final_synthesis": {
                "conclusion": "A concise test recommendation.",
                "key_considerations": [],
                "recommendation": "",
                "next_steps": [],
            },
        }

    monkeypatch.setattr(main, "run_multi_agent_discussion", fake_workflow)
    response = client.post(
        "/api/decision",
        json={"original_input": "Help me validate this idea.", "conversation_id": conversation_id},
    )

    assert response.status_code == 200, response.text
    assert response.json()["conversation_id"] == conversation_id
    history = client.get(f"/api/conversations/{conversation_id}")
    assert history.status_code == 200
    assert [item["role"] for item in history.json()["messages"]] == ["user", "assistant"]


def test_rejects_invalid_conversation_id(client):
    response = client.post(
        "/api/decision",
        json={"original_input": "Test idea", "conversation_id": "not-a-uuid"},
    )
    assert response.status_code == 400


def test_rejects_blank_decision_input(client):
    response = client.post("/api/decision", json={"original_input": "   "})
    assert response.status_code == 422


def test_document_endpoint_rejects_non_pdf(client):
    response = client.post(
        "/api/decision/with-document",
        data={"original_input": "Summarise this file"},
        files=[("files", ("notes.txt", b"not a PDF", "text/plain"))],
    )
    assert response.status_code == 400, response.text
    assert "Only PDF files" in response.json()["detail"]
