import re

from .models import SlotData

ACCOUNT_RE = re.compile(r"\b(?:acc|account)\s*[:#-]?\s*(\d{6,12})\b", re.IGNORECASE)

PLAN_TYPES = [
    "prepaid",
    "postpaid",
    "family",
    "unlimited",
    "student",
    "business",
    "data-only",
]

QUERY_TYPES = {
    "billing": "billing",
    "invoice": "billing",
    "refund": "billing",
    "plan": "plan",
    "upgrade": "plan",
    "downgrade": "plan",
    "coverage": "coverage",
    "signal": "coverage",
    "outage": "coverage",
    "support": "support",
    "issue": "support",
    "error": "support",
}


def extract_slots(text: str) -> SlotData:
    lowered = text.lower()

    account_match = ACCOUNT_RE.search(text)
    account_id = account_match.group(1) if account_match else None

    plan_type = next((plan for plan in PLAN_TYPES if plan in lowered), None)

    query_type = None
    for token, mapped in QUERY_TYPES.items():
        if token in lowered:
            query_type = mapped
            break

    return SlotData(account_id=account_id, plan_type=plan_type, query_type=query_type)
