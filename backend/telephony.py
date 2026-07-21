import base64
import hashlib
import hmac
from collections.abc import Mapping
from xml.etree import ElementTree

from .config import VoiceConfig


def compute_twilio_signature(url: str, params: Mapping[str, str], auth_token: str) -> str:
    payload = url + "".join(f"{key}{params[key]}" for key in sorted(params))
    digest = hmac.new(auth_token.encode("utf-8"), payload.encode("utf-8"), hashlib.sha1).digest()
    return base64.b64encode(digest).decode("ascii")


def verify_twilio_signature(url: str, params: Mapping[str, str], auth_token: str, supplied: str) -> bool:
    expected = compute_twilio_signature(url, params, auth_token)
    return hmac.compare_digest(expected, supplied)


def _serialize(root: ElementTree.Element) -> str:
    return ElementTree.tostring(root, encoding="unicode", short_empty_elements=True)


def incoming_twiml(action_url: str, config: VoiceConfig, locale: str | None = None) -> str:
    selected_locale = locale if locale in config.supported_locales else config.default_locale
    response = ElementTree.Element("Response")
    gather = ElementTree.SubElement(
        response,
        "Gather",
        {
            "input": "speech dtmf",
            "action": action_url,
            "method": "POST",
            "language": selected_locale,
            "speechTimeout": config.speech_timeout,
        },
    )
    say = ElementTree.SubElement(
        gather,
        "Say",
        {"voice": config.twilio_voice, "language": selected_locale},
    )
    say.text = "Welcome to TeleConnect support. How can I help with billing, plans, coverage, or service?"
    ElementTree.SubElement(response, "Redirect", {"method": "POST"}).text = action_url
    return _serialize(response)


def response_twiml(action_url: str, answer: str, config: VoiceConfig, locale: str | None = None) -> str:
    selected_locale = locale if locale in config.supported_locales else config.default_locale
    response = ElementTree.Element("Response")
    say = ElementTree.SubElement(response, "Say", {"voice": config.twilio_voice, "language": selected_locale})
    say.text = answer
    gather = ElementTree.SubElement(
        response,
        "Gather",
        {
            "input": "speech dtmf",
            "action": action_url,
            "method": "POST",
            "language": selected_locale,
            "speechTimeout": config.speech_timeout,
        },
    )
    follow_up = ElementTree.SubElement(
        gather,
        "Say",
        {"voice": config.twilio_voice, "language": selected_locale},
    )
    follow_up.text = "You can ask another question, or hang up when finished."
    return _serialize(response)
