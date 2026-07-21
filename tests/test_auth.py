from datetime import UTC, datetime, timedelta

import jwt
import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from backend.auth import issue_access_token, validate_client_credentials, verify_access_token
from backend.config import Settings


def test_client_credentials_token(client: TestClient) -> None:
    response = client.post(
        "/oauth/token",
        data={
            "grant_type": "client_credentials",
            "client_id": "test-client",
            "client_secret": "test-secret",
        },
    )
    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["expires_in"] == 1800


@pytest.mark.parametrize(
    "client_id,client_secret",
    [("wrong", "test-secret"), ("test-client", "wrong"), ("", "")],
)
def test_invalid_client_credentials_are_rejected(
    client: TestClient,
    client_id: str,
    client_secret: str,
) -> None:
    response = client.post(
        "/oauth/token",
        data={"grant_type": "client_credentials", "client_id": client_id, "client_secret": client_secret},
    )
    assert response.status_code in {401, 422}


def test_wrong_grant_type_is_rejected(client: TestClient) -> None:
    response = client.post(
        "/oauth/token",
        data={"grant_type": "password", "client_id": "test-client", "client_secret": "test-secret"},
    )
    assert response.status_code == 400


def test_issued_token_round_trips(settings: Settings) -> None:
    token = issue_access_token(settings, "service-a")
    payload = verify_access_token(settings, token)
    assert payload["sub"] == "service-a"
    assert payload["aud"] == "teleconnect-api"


def test_expired_token_is_rejected(settings: Settings) -> None:
    expired = jwt.encode(
        {
            "sub": "service-a",
            "aud": "teleconnect-api",
            "iss": "teleconnect-local-issuer",
            "iat": datetime.now(UTC) - timedelta(minutes=2),
            "exp": datetime.now(UTC) - timedelta(minutes=1),
        },
        settings.auth_secret,
        algorithm="HS256",
    )
    with pytest.raises(HTTPException):
        verify_access_token(settings, expired)


def test_direct_credential_validation(settings: Settings) -> None:
    validate_client_credentials(settings, "test-client", "test-secret")
    with pytest.raises(HTTPException):
        validate_client_credentials(settings, "test-client", "bad-secret")
