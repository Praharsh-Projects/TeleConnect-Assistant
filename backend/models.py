from datetime import datetime

from pydantic import BaseModel, Field


class SlotData(BaseModel):
    account_id: str | None = None
    plan_type: str | None = None
    query_type: str | None = None


class ChatRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=128)
    message: str = Field(min_length=1, max_length=4000)


class VoiceRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=128)
    transcript: str = Field(min_length=1, max_length=4000)


class ChatResponse(BaseModel):
    session_id: str
    intent: str
    slots: SlotData
    response: str
    retrieved_context: list[str]


class HistoryItem(BaseModel):
    user_input: str
    intent: str
    bot_response: str
    timestamp: datetime


class HistoryResponse(BaseModel):
    session_id: str
    items: list[HistoryItem]
