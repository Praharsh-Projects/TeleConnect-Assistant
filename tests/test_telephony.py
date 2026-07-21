from xml.etree import ElementTree

import pytest
from fastapi.testclient import TestClient

from backend.telephony import compute_twilio_signature, incoming_twiml, verify_twilio_signature


def signed_headers(path: str, params: dict[str, str]) -> dict[str, str]:
    signature = compute_twilio_signature(f"http://testserver{path}", params, "test-twilio-token")
    return {"X-Twilio-Signature": signature}


def test_signature_round_trip() -> None:
    params = {"CallSid": "CA123", "From": "+46000000000"}
    signature = compute_twilio_signature("https://example.test/incoming", params, "secret")
    assert verify_twilio_signature("https://example.test/incoming", params, "secret", signature)
    assert not verify_twilio_signature("https://example.test/incoming", params, "wrong", signature)


def test_incoming_webhook_returns_speech_gather(client: TestClient) -> None:
    path = "/api/v1/voice/twilio/incoming"
    params = {"CallSid": "CA123", "From": "+46000000000", "Language": "sv-SE"}
    response = client.post(path, data=params, headers=signed_headers(path, params))
    assert response.status_code == 200
    root = ElementTree.fromstring(response.text)
    gather = root.find("Gather")
    assert gather is not None
    assert gather.attrib["input"] == "speech dtmf"
    assert gather.attrib["language"] == "sv-SE"
    assert root.find(".//Say") is not None


def test_incoming_webhook_rejects_bad_signature(client: TestClient) -> None:
    response = client.post(
        "/api/v1/voice/twilio/incoming",
        data={"CallSid": "CA123"},
        headers={"X-Twilio-Signature": "invalid"},
    )
    assert response.status_code == 401


def test_voice_turn_processes_transcript(client: TestClient) -> None:
    path = "/api/v1/voice/twilio/turn"
    params = {"CallSid": "CA456", "SpeechResult": "I need help with network coverage", "Language": "en-US"}
    response = client.post(path, data=params, headers=signed_headers(path, params))
    assert response.status_code == 200
    assert "kb-coverage-and-network" in response.text
    assert "speech dtmf" in response.text


def test_voice_turn_requires_transcript(client: TestClient) -> None:
    path = "/api/v1/voice/twilio/turn"
    params = {"CallSid": "CA456"}
    response = client.post(path, data=params, headers=signed_headers(path, params))
    assert response.status_code == 422


def test_status_webhook_returns_no_content(client: TestClient) -> None:
    path = "/api/v1/voice/twilio/status"
    params = {"CallSid": "CA789", "CallStatus": "completed"}
    response = client.post(path, data=params, headers=signed_headers(path, params))
    assert response.status_code == 204


@pytest.mark.parametrize("locale", ["de-DE", "", None])
def test_unsupported_locale_falls_back(locale: str | None, client: TestClient) -> None:
    config = client.app.state.assistant_config.voice
    xml = incoming_twiml("https://example.test/turn", config, locale)
    assert 'language="en-US"' in xml
