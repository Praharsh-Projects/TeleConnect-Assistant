from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import ChatRequest, ChatResponse
from ..service import process_message

router = APIRouter(prefix="", tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest, db: Session = Depends(get_db)) -> ChatResponse:
    return process_message(session_id=payload.session_id, message=payload.message, db=db)
