from fastapi import APIRouter, HTTPException, Request, status

from ..auth import ClientId, ClientSecret, GrantType, issue_access_token, validate_client_credentials
from ..models import TokenResponse

router = APIRouter(tags=["authentication"])


@router.post("/oauth/token", response_model=TokenResponse)
def token(
    request: Request,
    grant_type: GrantType,
    client_id: ClientId,
    client_secret: ClientSecret,
) -> TokenResponse:
    if grant_type != "client_credentials":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="grant_type must be client_credentials",
        )
    settings = request.app.state.settings
    validate_client_credentials(settings, client_id, client_secret)
    return TokenResponse(
        access_token=issue_access_token(settings, client_id),
        expires_in=settings.token_ttl_seconds,
    )
