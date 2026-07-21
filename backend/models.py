from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class SlotData(BaseModel):
    account_id: str | None = None
    plan_type: str | None = None
    query_type: str | None = None


class Citation(BaseModel):
    evidence_id: str
    title: str
    source: str
    snippet: str
    relevance: float = Field(ge=0.0, le=1.0)


class ToolEvent(BaseModel):
    tool: str
    status: Literal["executed", "needs_input", "denied"]
    reference: str | None = None
    detail: str


class ChatRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=128, pattern=r"^[A-Za-z0-9._:-]+$")
    message: str = Field(min_length=1, max_length=4000)
    locale: str = Field(default="en-US", min_length=2, max_length=16)


class ChatResponse(BaseModel):
    request_id: str
    session_id: str
    channel: Literal["chat", "voice"]
    intent: str
    slots: SlotData
    answer: str
    citations: list[Citation]
    guardrail_events: list[str]
    tool_events: list[ToolEvent]
    provider: str
    prompt_version: str
    latency_ms: float = Field(ge=0.0)


class HistoryItem(BaseModel):
    request_id: str
    channel: str
    redacted_user_input: str
    intent: str
    bot_response: str
    provider: str
    timestamp: datetime


class HistoryResponse(BaseModel):
    session_id: str
    items: list[HistoryItem]


class TokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int


class ReadinessResponse(BaseModel):
    status: Literal["ready", "not_ready"]
    environment: str
    knowledge_chunks: int
    llm_provider: str
