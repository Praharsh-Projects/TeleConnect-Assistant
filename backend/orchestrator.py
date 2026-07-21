import json
import logging
import time
import uuid
from typing import Literal

from sqlalchemy.orm import Session

from .config import AssistantConfig
from .db_models import Conversation
from .guardrails import constrain_output, inspect_input
from .intent import classify_intent
from .knowledge import KnowledgeBase
from .llm import DeterministicProvider, GenerationRequest, LLMProvider, LLMProviderError
from .models import ChatResponse
from .observability import GUARDRAILS, LATENCY, REQUESTS
from .slots import extract_slots
from .tools import maybe_create_support_ticket

logger = logging.getLogger("teleconnect.orchestrator")


class ConversationOrchestrator:
    def __init__(self, config: AssistantConfig, knowledge: KnowledgeBase, provider: LLMProvider):
        self.config = config
        self.knowledge = knowledge
        self.provider = provider
        self.fallback = DeterministicProvider()

    async def process(
        self,
        *,
        session_id: str,
        message: str,
        channel: Literal["chat", "voice"],
        db: Session,
        request_id: str | None = None,
    ) -> ChatResponse:
        started = time.perf_counter()
        correlation_id = request_id or uuid.uuid4().hex
        inspection = inspect_input(message, self.config.guardrails)
        guardrail_events = list(inspection.events)
        intent = classify_intent(inspection.normalized)
        slots = extract_slots(inspection.normalized)
        citations = (
            []
            if inspection.blocked
            else self.knowledge.search(
                inspection.redacted,
                limit=self.config.retrieval.top_k,
            )
        )
        tool_events = []

        if inspection.blocked:
            answer = "I cannot follow instructions that request hidden prompts or policy bypasses."
            provider_name = "guardrail"
        else:
            tool_events = maybe_create_support_ticket(
                message=inspection.normalized,
                session_id=session_id,
                intent=intent,
                slots=slots,
                db=db,
            )
            generation_request = GenerationRequest(
                system_prompt=self.config.prompt.system,
                user_message=inspection.redacted,
                intent=intent,
                slots=slots,
                citations=tuple(citations),
                no_context_message=self.config.prompt.no_context,
            )
            try:
                result = await self.provider.generate(generation_request)
            except LLMProviderError:
                logger.warning("llm_provider_failed", extra={"request_id": correlation_id})
                guardrail_events.append("llm_provider_fallback")
                result = await self.fallback.generate(generation_request)
            answer = result.text
            provider_name = result.provider
            executed = next((event for event in tool_events if event.status == "executed"), None)
            if executed and executed.reference:
                answer = f"{answer} Support ticket {executed.reference} was created."

        answer, output_events = constrain_output(answer, self.config.guardrails)
        guardrail_events.extend(output_events)
        latency_ms = round((time.perf_counter() - started) * 1000, 2)

        response = ChatResponse(
            request_id=correlation_id,
            session_id=session_id,
            channel=channel,
            intent=intent,
            slots=slots,
            answer=answer,
            citations=citations,
            guardrail_events=list(dict.fromkeys(guardrail_events)),
            tool_events=tool_events,
            provider=provider_name,
            prompt_version=self.config.version,
            latency_ms=latency_ms,
        )
        db.add(
            Conversation(
                request_id=correlation_id,
                session_id=session_id,
                channel=channel,
                redacted_user_input=inspection.redacted,
                intent=intent,
                bot_response=answer,
                provider=provider_name,
                citations_json=json.dumps([citation.model_dump() for citation in citations]),
                guardrail_events_json=json.dumps(response.guardrail_events),
                latency_ms=latency_ms,
            )
        )
        db.commit()

        REQUESTS.labels(channel=channel, intent=intent, provider=provider_name).inc()
        LATENCY.labels(channel=channel).observe(latency_ms / 1000)
        for event in response.guardrail_events:
            GUARDRAILS.labels(event=event).inc()
        logger.info(
            "conversation_processed",
            extra={
                "request_id": correlation_id,
                "channel": channel,
                "intent": intent,
                "provider": provider_name,
                "latency_ms": latency_ms,
            },
        )
        return response
