import hmac
from datetime import UTC, datetime, timedelta
from typing import Annotated

import jwt
from fastapi import Depends, Form, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from jwt import InvalidTokenError

from .config import Settings

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/oauth/token", auto_error=False)


def issue_access_token(settings: Settings, subject: str) -> str:
    now = datetime.now(UTC)
    payload = {
        "sub": subject,
        "aud": "teleconnect-api",
        "iss": "teleconnect-local-issuer",
        "iat": now,
        "exp": now + timedelta(seconds=settings.token_ttl_seconds),
        "scope": "chat:write history:read knowledge:reload",
    }
    return jwt.encode(payload, settings.auth_secret, algorithm="HS256")


def verify_access_token(settings: Settings, token: str) -> dict[str, object]:
    try:
        return jwt.decode(
            token,
            settings.auth_secret,
            algorithms=["HS256"],
            audience="teleconnect-api",
            issuer="teleconnect-local-issuer",
        )
    except InvalidTokenError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid bearer token") from exc


async def require_service_token(
    request: Request,
    token: Annotated[str | None, Depends(oauth2_scheme)],
) -> dict[str, object]:
    settings: Settings = request.app.state.settings
    if not settings.auth_required:
        return {"sub": "development-auth-disabled", "scope": "*"}
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="bearer token required")
    return verify_access_token(settings, token)


def validate_client_credentials(settings: Settings, client_id: str, client_secret: str) -> None:
    client_matches = hmac.compare_digest(client_id, settings.oauth_client_id)
    secret_matches = hmac.compare_digest(client_secret, settings.oauth_client_secret)
    if not (client_matches and secret_matches):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid client credentials")


ClientId = Annotated[str, Form(min_length=1, max_length=128)]
ClientSecret = Annotated[str, Form(min_length=1, max_length=256)]
GrantType = Annotated[str, Form(min_length=1, max_length=64)]
