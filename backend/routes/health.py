from typing import Annotated

from fastapi import APIRouter, Depends, Request

from ..auth import require_service_token
from ..models import ReadinessResponse

router = APIRouter(tags=["operations"])


@router.get("/health/live")
def liveness() -> dict[str, str]:
    return {"status": "alive"}


@router.get("/health/ready", response_model=ReadinessResponse)
def readiness(request: Request) -> ReadinessResponse:
    chunks = request.app.state.knowledge.count()
    return ReadinessResponse(
        status="ready" if chunks > 0 else "not_ready",
        environment=request.app.state.settings.environment,
        knowledge_chunks=chunks,
        llm_provider=request.app.state.settings.llm_provider,
    )


@router.post("/api/v1/knowledge/reload", response_model=ReadinessResponse)
def reload_knowledge(
    request: Request,
    _principal: Annotated[dict[str, object], Depends(require_service_token)],
) -> ReadinessResponse:
    chunks = request.app.state.knowledge.rebuild()
    return ReadinessResponse(
        status="ready" if chunks > 0 else "not_ready",
        environment=request.app.state.settings.environment,
        knowledge_chunks=chunks,
        llm_provider=request.app.state.settings.llm_provider,
    )
