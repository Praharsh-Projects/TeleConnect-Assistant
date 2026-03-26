import os
from pathlib import Path

from fastapi.testclient import TestClient

os.environ["DATABASE_URL"] = "sqlite:///./test_teleconnect.db"
os.environ["KNOWLEDGE_BASE_PATH"] = str(Path("knowledge_base/telecom_faq.md"))

from backend.database import Base, engine
from backend.main import app

client = TestClient(app)


def setup_module() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def teardown_module() -> None:
    Base.metadata.drop_all(bind=engine)
    db_file = Path("test_teleconnect.db")
    if db_file.exists():
        db_file.unlink()


def test_chat_endpoint() -> None:
    response = client.post(
        "/chat",
        json={
            "session_id": "s-1",
            "message": "My bill has an extra charge, account 12345678",
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["intent"] == "billing_inquiry"
    assert body["slots"]["account_id"] == "12345678"
    assert body["response"]


def test_history_endpoint() -> None:
    client.post(
        "/chat",
        json={"session_id": "s-2", "message": "Need help with data plan"},
    )
    client.post(
        "/chat",
        json={"session_id": "s-2", "message": "Can you upgrade it?"},
    )

    response = client.get("/history/s-2")
    assert response.status_code == 200
    body = response.json()
    assert body["session_id"] == "s-2"
    assert len(body["items"]) == 2


def test_voice_endpoint() -> None:
    response = client.post(
        "/voice",
        json={"session_id": "voice-1", "transcript": "Coverage in Uppsala"},
    )
    assert response.status_code == 200
    assert response.json()["intent"] == "coverage_check"
