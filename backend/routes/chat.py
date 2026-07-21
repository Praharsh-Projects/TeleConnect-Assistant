from typing import Annotated

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from ..auth import require_service_token
from ..database import get_db
from ..models import ChatRequest, ChatResponse

router = APIRouter(prefix="/api/v1", tags=["chat"])


@router.post("/chat/messages", response_model=ChatResponse)
async def chat(
    payload: ChatRequest,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    _principal: Annotated[dict[str, object], Depends(require_service_token)],
) -> ChatResponse:
    return await request.app.state.orchestrator.process(
        session_id=payload.session_id,
        message=payload.message,
        channel="chat",
        db=db,
        request_id=request.state.request_id,
    )
