import os

from .models import SlotData

FALLBACK_INTENT_PROMPTS = {
    "billing_inquiry": "I can help with billing. I need your account ID to inspect recent charges.",
    "data_plan_query": "I can help with data plans. Tell me your current plan type so I can suggest options.",
    "coverage_check": "I can check network coverage. Share your city or postal code for better accuracy.",
    "technical_support": "I can help troubleshoot. Describe the issue and device type to continue.",
    "general_query": "I can help with billing, plans, coverage, and technical support.",
}


def _slot_summary(slots: SlotData) -> str:
    pieces = []
    if slots.account_id:
        pieces.append(f"account_id={slots.account_id}")
    if slots.plan_type:
        pieces.append(f"plan_type={slots.plan_type}")
    if slots.query_type:
        pieces.append(f"query_type={slots.query_type}")
    return ", ".join(pieces) if pieces else "no slots detected"


def _local_response(intent: str, slots: SlotData, retrieved_context: list[str]) -> str:
    base = FALLBACK_INTENT_PROMPTS.get(intent, FALLBACK_INTENT_PROMPTS["general_query"])
    context_hint = retrieved_context[0][:220] + "..." if retrieved_context else "No KB match found."
    return f"{base}\nDetected: {_slot_summary(slots)}\nRelevant FAQ: {context_hint}"


def _openai_response(user_message: str, intent: str, slots: SlotData, retrieved_context: list[str]) -> str:
    try:
        from langchain_core.output_parsers import StrOutputParser
        from langchain_core.prompts import ChatPromptTemplate
        from langchain_openai import ChatOpenAI
    except ImportError:
        return _local_response(intent, slots, retrieved_context)

    llm = ChatOpenAI(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        temperature=0.2,
        api_key=os.getenv("OPENAI_API_KEY"),
    )

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are a telecom support assistant. Keep answers concise, safe, and practical.",
            ),
            (
                "human",
                "User message: {user_message}\nIntent: {intent}\nSlots: {slots}\nContext: {context}",
            ),
        ]
    )
    chain = prompt | llm | StrOutputParser()
    return chain.invoke(
        {
            "user_message": user_message,
            "intent": intent,
            "slots": _slot_summary(slots),
            "context": "\n\n".join(retrieved_context) if retrieved_context else "No context",
        }
    )


def generate_response(user_message: str, intent: str, slots: SlotData, retrieved_context: list[str]) -> str:
    use_openai = os.getenv("USE_OPENAI", "false").lower() == "true"
    api_key = os.getenv("OPENAI_API_KEY", "").strip()

    if use_openai and api_key:
        try:
            return _openai_response(user_message, intent, slots, retrieved_context)
        except Exception:
            return _local_response(intent, slots, retrieved_context)

    return _local_response(intent, slots, retrieved_context)
