from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..auth import require_service_token
from ..database import get_db
from ..db_models import Conversation
from ..models import HistoryItem, HistoryResponse

router = APIRouter(prefix="/api/v1", tags=["history"])


@router.get("/history/{session_id}", response_model=HistoryResponse)
def history(
    session_id: str,
    db: Annotated[Session, Depends(get_db)],
    _principal: Annotated[dict[str, object], Depends(require_service_token)],
) -> HistoryResponse:
    rows = db.execute(
        select(Conversation)
        .where(Conversation.session_id == session_id)
        .order_by(Conversation.created_at.asc())
    ).scalars()
    return HistoryResponse(
        session_id=session_id,
        items=[
            HistoryItem(
                request_id=row.request_id,
                channel=row.channel,
                redacted_user_input=row.redacted_user_input,
                intent=row.intent,
                bot_response=row.bot_response,
                provider=row.provider,
                timestamp=row.created_at,
            )
            for row in rows
        ],
    )
