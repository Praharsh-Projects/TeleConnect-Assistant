from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import ChatResponse, VoiceRequest
from ..service import process_message

router = APIRouter(prefix="", tags=["voice"])


@router.post("/voice", response_model=ChatResponse)
def voice(payload: VoiceRequest, db: Session = Depends(get_db)) -> ChatResponse:
    # Text-based voice stub. Real STT/TTS integration can wrap this endpoint.
    return process_message(session_id=payload.session_id, message=payload.transcript, db=db)
