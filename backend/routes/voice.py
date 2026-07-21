from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import Response
from sqlalchemy.orm import Session

from ..database import get_db
from ..telephony import incoming_twiml, response_twiml, verify_twilio_signature

router = APIRouter(prefix="/api/v1/voice/twilio", tags=["voice and telephony"])


async def _validated_form(request: Request) -> dict[str, str]:
    form = await request.form()
    params = {str(key): str(value) for key, value in form.multi_items()}
    settings = request.app.state.settings
    signed_url = f"{settings.public_base_url.rstrip('/')}{request.url.path}"
    supplied = request.headers.get("X-Twilio-Signature", "")
    if not verify_twilio_signature(signed_url, params, settings.twilio_auth_token, supplied):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid telephony signature")
    return params


@router.post("/incoming")
async def incoming(request: Request) -> Response:
    params = await _validated_form(request)
    locale = params.get("Language")
    action_url = f"{request.app.state.settings.public_base_url.rstrip('/')}/api/v1/voice/twilio/turn"
    xml = incoming_twiml(action_url, request.app.state.assistant_config.voice, locale)
    return Response(content=xml, media_type="application/xml")


@router.post("/turn")
async def turn(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
) -> Response:
    params = await _validated_form(request)
    transcript = params.get("SpeechResult", "").strip()
    call_sid = params.get("CallSid", "unknown-call")
    if not transcript:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="SpeechResult is required",
        )
    result = await request.app.state.orchestrator.process(
        session_id=call_sid,
        message=transcript,
        channel="voice",
        db=db,
        request_id=request.state.request_id,
    )
    action_url = f"{request.app.state.settings.public_base_url.rstrip('/')}/api/v1/voice/twilio/turn"
    xml = response_twiml(
        action_url,
        result.answer,
        request.app.state.assistant_config.voice,
        params.get("Language"),
    )
    return Response(content=xml, media_type="application/xml")


@router.post("/status", status_code=status.HTTP_204_NO_CONTENT)
async def call_status(request: Request) -> Response:
    await _validated_form(request)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
