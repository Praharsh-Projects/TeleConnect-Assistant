from functools import lru_cache
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class PromptConfig(BaseModel):
    system: str
    no_context: str


class RetrievalConfig(BaseModel):
    top_k: int = Field(default=3, ge=1, le=10)
    minimum_terms: int = Field(default=1, ge=1, le=5)


class GuardrailConfig(BaseModel):
    blocked_markers: list[str]
    maximum_answer_characters: int = Field(default=1200, ge=200, le=4000)


class VoiceConfig(BaseModel):
    default_locale: str
    supported_locales: list[str]
    twilio_voice: str
    speech_timeout: str


class AssistantConfig(BaseModel):
    version: str
    prompt: PromptConfig
    retrieval: RetrievalConfig
    guardrails: GuardrailConfig
    voice: VoiceConfig


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="TELECONNECT_",
        extra="ignore",
    )

    environment: Literal["development", "uat", "production"] = "development"
    database_url: str = "sqlite:///./teleconnect.db"
    knowledge_database_path: Path = Path("./data/knowledge.db")
    knowledge_base_path: Path = Path("./knowledge_base/telecom_faq.md")
    assistant_config_path: Path = Path("./config/assistant.yaml")
    auth_secret: str = "development-only-secret-change-me"
    oauth_client_id: str = "teleconnect-local-client"
    oauth_client_secret: str = "teleconnect-local-secret"
    auth_required: bool = True
    token_ttl_seconds: int = Field(default=1800, ge=60, le=86400)
    public_base_url: str = "http://localhost:8000"
    twilio_auth_token: str = "development-twilio-token"
    llm_provider: Literal["deterministic", "ollama"] = "deterministic"
    ollama_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "qwen2.5:7b-instruct"
    request_timeout_seconds: float = Field(default=20.0, ge=1.0, le=120.0)
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    @property
    def allowed_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    def validate_runtime(self) -> None:
        if self.environment == "production":
            unsafe = {
                "development-only-secret-change-me",
                "teleconnect-local-secret",
                "development-twilio-token",
            }
            if (
                self.auth_secret in unsafe
                or self.oauth_client_secret in unsafe
                or self.twilio_auth_token in unsafe
            ):
                raise ValueError("production requires externally supplied authentication secrets")


def load_assistant_config(path: Path) -> AssistantConfig:
    with path.open("r", encoding="utf-8") as handle:
        payload = yaml.safe_load(handle)
    return AssistantConfig.model_validate(payload)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
