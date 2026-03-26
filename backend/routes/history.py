from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..db_models import Conversation
from ..models import HistoryItem, HistoryResponse

router = APIRouter(prefix="", tags=["history"])


@router.get("/history/{session_id}", response_model=HistoryResponse)
def history(session_id: str, db: Session = Depends(get_db)) -> HistoryResponse:
    query = (
        select(Conversation)
        .where(Conversation.session_id == session_id)
        .order_by(Conversation.created_at.asc())
    )
    rows = db.execute(query).scalars().all()

    return HistoryResponse(
        session_id=session_id,
        items=[
            HistoryItem(
                user_input=row.user_input,
                intent=row.intent,
                bot_response=row.bot_response,
                timestamp=row.created_at,
            )
            for row in rows
        ],
    )
