import hashlib
import re
import uuid

from sqlalchemy.orm import Session

from .db_models import SupportTicket
from .models import SlotData, ToolEvent

TICKET_REQUEST = re.compile(r"\b(?:create|open|raise|log)\s+(?:a\s+)?(?:support\s+)?ticket\b", re.IGNORECASE)


def maybe_create_support_ticket(
    *,
    message: str,
    session_id: str,
    intent: str,
    slots: SlotData,
    db: Session,
) -> list[ToolEvent]:
    if not TICKET_REQUEST.search(message):
        return []
    if intent != "technical_support":
        return [
            ToolEvent(
                tool="create_support_ticket",
                status="denied",
                detail="tool is limited to support intent",
            )
        ]
    if not slots.account_id:
        return [
            ToolEvent(
                tool="create_support_ticket",
                status="needs_input",
                detail="an account ID is required before ticket creation",
            )
        ]
    reference = f"TC-{uuid.uuid4().hex[:8].upper()}"
    account_id_hash = hashlib.sha256(slots.account_id.encode("utf-8")).hexdigest()
    db.add(
        SupportTicket(
            reference=reference,
            session_id=session_id,
            account_id_hash=account_id_hash,
            category=intent,
        )
    )
    return [
        ToolEvent(
            tool="create_support_ticket",
            status="executed",
            reference=reference,
            detail="ticket stored with a one-way account identifier hash",
        )
    ]
