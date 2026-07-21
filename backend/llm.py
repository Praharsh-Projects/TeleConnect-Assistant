from dataclasses import dataclass
from typing import Protocol

import httpx

from .models import Citation, SlotData


@dataclass(frozen=True)
class GenerationRequest:
    system_prompt: str
    user_message: str
    intent: str
    slots: SlotData
    citations: tuple[Citation, ...]
    no_context_message: str


@dataclass(frozen=True)
class GenerationResult:
    text: str
    provider: str


class LLMProviderError(RuntimeError):
    pass


class LLMProvider(Protocol):
    async def generate(self, request: GenerationRequest) -> GenerationResult: ...


def render_grounded_prompt(request: GenerationRequest) -> str:
    context = "\n".join(f"[{item.evidence_id}] {item.title}: {item.snippet}" for item in request.citations)
    slot_values = request.slots.model_dump(exclude_none=True)
    return (
        f"{request.system_prompt}\n\n"
        f"INTENT: {request.intent}\n"
        f"SLOTS: {slot_values}\n"
        f"APPROVED KNOWLEDGE:\n{context or 'NONE'}\n\n"
        f"USER MESSAGE: {request.user_message}\n"
        "Return only the answer for the user."
    )


class DeterministicProvider:
    name = "deterministic-grounded"

    async def generate(self, request: GenerationRequest) -> GenerationResult:
        if not request.citations:
            return GenerationResult(request.no_context_message, self.name)
        evidence = request.citations[0]
        prefix = {
            "billing_inquiry": "For this billing request",
            "data_plan_query": "For this plan request",
            "coverage_check": "For this coverage request",
            "technical_support": "For this support request",
        }.get(request.intent, "Based on the approved support information")
        return GenerationResult(f"{prefix}: {evidence.snippet} [{evidence.evidence_id}]", self.name)


class OllamaProvider:
    name = "ollama"

    def __init__(
        self,
        base_url: str,
        model: str,
        timeout: float,
        transport: httpx.AsyncBaseTransport | None = None,
    ):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout
        self.transport = transport

    async def generate(self, request: GenerationRequest) -> GenerationResult:
        payload = {
            "model": self.model,
            "stream": False,
            "messages": [{"role": "user", "content": render_grounded_prompt(request)}],
            "options": {"temperature": 0.1},
        }
        try:
            async with httpx.AsyncClient(timeout=self.timeout, transport=self.transport) as client:
                response = await client.post(f"{self.base_url}/api/chat", json=payload)
                response.raise_for_status()
                body = response.json()
                text = str(body["message"]["content"]).strip()
        except (httpx.HTTPError, KeyError, TypeError, ValueError) as exc:
            raise LLMProviderError("Ollama request failed") from exc
        if not text:
            raise LLMProviderError("Ollama returned an empty response")
        return GenerationResult(text, f"ollama:{self.model}")
