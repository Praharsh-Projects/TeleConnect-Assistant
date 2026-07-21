import asyncio
import json

import httpx
import pytest

from backend.llm import (
    DeterministicProvider,
    GenerationRequest,
    LLMProviderError,
    OllamaProvider,
    render_grounded_prompt,
)
from backend.models import Citation, SlotData


def generation_request(with_context: bool = True) -> GenerationRequest:
    citations = (
        (
            Citation(
                evidence_id="kb-billing",
                title="Billing",
                source="kb.md",
                snippet="Invoice disputes require account verification.",
                relevance=0.9,
            ),
        )
        if with_context
        else ()
    )
    return GenerationRequest(
        system_prompt="Use approved knowledge only.",
        user_message="Why is my bill high?",
        intent="billing_inquiry",
        slots=SlotData(query_type="billing"),
        citations=citations,
        no_context_message="No approved answer.",
    )


def test_grounded_prompt_contains_policy_context_and_user_message() -> None:
    prompt = render_grounded_prompt(generation_request())
    assert "Use approved knowledge only" in prompt
    assert "[kb-billing]" in prompt
    assert "Why is my bill high?" in prompt


def test_deterministic_provider_cites_evidence() -> None:
    result = asyncio.run(DeterministicProvider().generate(generation_request()))
    assert result.provider == "deterministic-grounded"
    assert "[kb-billing]" in result.text


def test_deterministic_provider_refuses_without_context() -> None:
    result = asyncio.run(DeterministicProvider().generate(generation_request(False)))
    assert result.text == "No approved answer."


def test_ollama_provider_parses_response() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        assert body["model"] == "local-model"
        assert "[kb-billing]" in body["messages"][0]["content"]
        return httpx.Response(200, json={"message": {"content": "Grounded answer [kb-billing]"}})

    provider = OllamaProvider("http://ollama.test", "local-model", 1.0, httpx.MockTransport(handler))
    result = asyncio.run(provider.generate(generation_request()))
    assert result.provider == "ollama:local-model"
    assert result.text == "Grounded answer [kb-billing]"


@pytest.mark.parametrize(
    "status,payload",
    [(500, {"error": "failed"}), (200, {}), (200, {"message": {"content": ""}})],
)
def test_ollama_provider_wraps_failures(status: int, payload: dict[str, object]) -> None:
    transport = httpx.MockTransport(lambda _request: httpx.Response(status, json=payload))
    provider = OllamaProvider("http://ollama.test", "local-model", 1.0, transport)
    with pytest.raises(LLMProviderError):
        asyncio.run(provider.generate(generation_request()))
