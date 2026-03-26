from sqlalchemy.orm import Session

from .agent import generate_response
from .db_models import Conversation
from .intent import classify_intent
from .models import ChatResponse
from .rag import retrieve_context
from .slots import extract_slots


def process_message(session_id: str, message: str, db: Session) -> ChatResponse:
    intent = classify_intent(message)
    slots = extract_slots(message)
    retrieved_context = retrieve_context(message)
    response = generate_response(message, intent, slots, retrieved_context)

    db_row = Conversation(
        session_id=session_id,
        user_input=message,
        intent=intent,
        bot_response=response,
    )
    db.add(db_row)
    db.commit()

    return ChatResponse(
        session_id=session_id,
        intent=intent,
        slots=slots,
        response=response,
        retrieved_context=retrieved_context,
    )
