from collections.abc import Generator
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.config import Settings
from backend.llm import LLMProvider
from backend.main import create_app

PROJECT_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    return Settings(
        _env_file=None,
        environment="development",
        database_url=f"sqlite:///{tmp_path / 'teleconnect-test.db'}",
        knowledge_database_path=tmp_path / "knowledge-test.db",
        knowledge_base_path=PROJECT_ROOT / "knowledge_base" / "telecom_faq.md",
        assistant_config_path=PROJECT_ROOT / "config" / "assistant.yaml",
        auth_secret="test-auth-secret-with-enough-entropy",
        oauth_client_id="test-client",
        oauth_client_secret="test-secret",
        twilio_auth_token="test-twilio-token",
        public_base_url="http://testserver",
        llm_provider="deterministic",
    )


@pytest.fixture
def app(settings: Settings) -> FastAPI:
    return create_app(settings)


@pytest.fixture
def client(app: FastAPI) -> Generator[TestClient, None, None]:
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def token(client: TestClient) -> str:
    response = client.post(
        "/oauth/token",
        data={
            "grant_type": "client_credentials",
            "client_id": "test-client",
            "client_secret": "test-secret",
        },
    )
    assert response.status_code == 200
    return str(response.json()["access_token"])


@pytest.fixture
def auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def client_with_provider(settings: Settings, provider: LLMProvider) -> TestClient:
    return TestClient(create_app(settings, provider=provider))
