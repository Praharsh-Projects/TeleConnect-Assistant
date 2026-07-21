import json
import logging
import time
import uuid
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from starlette.responses import Response

from .config import Settings, get_settings, load_assistant_config
from .database import Database
from .knowledge import KnowledgeBase
from .llm import DeterministicProvider, LLMProvider, OllamaProvider
from .orchestrator import ConversationOrchestrator
from .routes.auth import router as auth_router
from .routes.chat import router as chat_router
from .routes.health import router as health_router
from .routes.history import router as history_router
from .routes.voice import router as voice_router


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, object] = {
            "timestamp": self.formatTime(record, "%Y-%m-%dT%H:%M:%S%z"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        context_keys = (
            "request_id",
            "method",
            "path",
            "status_code",
            "latency_ms",
            "channel",
            "intent",
            "provider",
        )
        for key in context_keys:
            value = getattr(record, key, None)
            if value is not None:
                payload[key] = value
        return json.dumps(payload, separators=(",", ":"))


def configure_logging() -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(logging.INFO)


def create_app(settings: Settings | None = None, provider: LLMProvider | None = None) -> FastAPI:
    resolved = settings or get_settings()
    resolved.validate_runtime()
    assistant_config = load_assistant_config(resolved.assistant_config_path)
    database = Database(resolved.database_url)
    knowledge = KnowledgeBase(resolved.knowledge_database_path, resolved.knowledge_base_path)
    if provider is None:
        provider = (
            OllamaProvider(
                resolved.ollama_url,
                resolved.ollama_model,
                resolved.request_timeout_seconds,
            )
            if resolved.llm_provider == "ollama"
            else DeterministicProvider()
        )
    orchestrator = ConversationOrchestrator(assistant_config, knowledge, provider)

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        configure_logging()
        database.create_schema()
        knowledge.rebuild()
        yield
        knowledge.close()
        database.close()

    app = FastAPI(
        title="TeleConnect Conversational AI Integration Service",
        version="2.0.0",
        description="Authenticated chat, RAG, guardrail, tool, and signed telephony integration service.",
        lifespan=lifespan,
    )
    app.state.settings = resolved
    app.state.assistant_config = assistant_config
    app.state.database = database
    app.state.knowledge = knowledge
    app.state.orchestrator = orchestrator
    app.add_middleware(
        CORSMiddleware,
        allow_origins=resolved.allowed_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["Authorization", "Content-Type", "X-Twilio-Signature", "X-Request-ID"],
    )

    @app.middleware("http")
    async def request_context(request: Request, call_next):  # type: ignore[no-untyped-def]
        started = time.perf_counter()
        request.state.request_id = request.headers.get("X-Request-ID", uuid.uuid4().hex)[:64]
        response = await call_next(request)
        response.headers["X-Request-ID"] = request.state.request_id
        logging.getLogger("teleconnect.http").info(
            "request_completed",
            extra={
                "request_id": request.state.request_id,
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "latency_ms": round((time.perf_counter() - started) * 1000, 2),
            },
        )
        return response

    @app.get("/metrics", include_in_schema=False)
    def metrics() -> Response:
        return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)

    app.include_router(auth_router)
    app.include_router(chat_router)
    app.include_router(history_router)
    app.include_router(voice_router)
    app.include_router(health_router)
    return app


app = create_app()
