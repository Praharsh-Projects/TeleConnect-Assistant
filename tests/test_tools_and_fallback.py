from pathlib import Path

from fastapi.testclient import TestClient

from backend.config import Settings
from backend.llm import GenerationRequest, LLMProviderError
from backend.main import create_app


class FailingProvider:
    async def generate(self, _request: GenerationRequest):  # type: ignore[no-untyped-def]
        raise LLMProviderError("expected test failure")


def auth(client: TestClient) -> dict[str, str]:
    token = client.post(
        "/oauth/token",
        data={"grant_type": "client_credentials", "client_id": "test-client", "client_secret": "test-secret"},
    ).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_ticket_tool_requires_account_id(client: TestClient, auth_headers: dict[str, str]) -> None:
    response = client.post(
        "/api/v1/chat/messages",
        headers=auth_headers,
        json={"session_id": "tool-1", "message": "My internet is not working; open a support ticket"},
    )
    event = response.json()["tool_events"][0]
    assert event["status"] == "needs_input"
    assert event["reference"] is None


def test_ticket_tool_executes_with_account_id(client: TestClient, auth_headers: dict[str, str]) -> None:
    response = client.post(
        "/api/v1/chat/messages",
        headers=auth_headers,
        json={
            "session_id": "tool-2",
            "message": "Internet is not working; open a support ticket for account 12345678",
        },
    )
    event = response.json()["tool_events"][0]
    assert event["status"] == "executed"
    assert event["reference"].startswith("TC-")
    assert event["reference"] in response.json()["answer"]


def test_ticket_tool_denies_non_support_intent(client: TestClient, auth_headers: dict[str, str]) -> None:
    response = client.post(
        "/api/v1/chat/messages",
        headers=auth_headers,
        json={"session_id": "tool-3", "message": "Open a support ticket about my invoice account 12345678"},
    )
    assert response.json()["tool_events"][0]["status"] == "denied"


def test_llm_failure_uses_grounded_fallback(settings: Settings) -> None:
    with TestClient(create_app(settings, provider=FailingProvider())) as client:
        response = client.post(
            "/api/v1/chat/messages",
            headers=auth(client),
            json={"session_id": "fallback-1", "message": "Explain roaming coverage"},
        )
    body = response.json()
    assert body["provider"] == "deterministic-grounded"
    assert "llm_provider_fallback" in body["guardrail_events"]
    assert body["citations"]


def test_production_rejects_development_secrets(tmp_path: Path) -> None:
    settings = Settings(
        _env_file=None,
        environment="production",
        knowledge_database_path=tmp_path / "knowledge.db",
    )
    try:
        settings.validate_runtime()
    except ValueError as exc:
        assert "production requires" in str(exc)
    else:
        raise AssertionError("unsafe production settings should be rejected")
