import re
import unicodedata
from dataclasses import dataclass

from .config import GuardrailConfig

CONTROL_CHARACTERS = re.compile(r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]")
EMAIL = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE)
PHONE = re.compile(r"(?<!\w)(?:\+?\d[\d .()-]{7,}\d)(?!\w)")
ACCOUNT = re.compile(r"(?i)(\b(?:acc|account)\s*[:#-]?\s*)\d{6,12}\b")


@dataclass(frozen=True)
class InputInspection:
    normalized: str
    redacted: str
    blocked: bool
    events: tuple[str, ...]


def normalize_text(text: str) -> str:
    normalized = unicodedata.normalize("NFKC", text)
    normalized = CONTROL_CHARACTERS.sub(" ", normalized)
    return " ".join(normalized.split())


def redact_pii(text: str) -> str:
    redacted = EMAIL.sub("[EMAIL_REDACTED]", text)
    redacted = ACCOUNT.sub(r"\1[ACCOUNT_REDACTED]", redacted)
    return PHONE.sub("[PHONE_REDACTED]", redacted)


def inspect_input(text: str, config: GuardrailConfig) -> InputInspection:
    normalized = normalize_text(text)
    lowered = normalized.casefold()
    matched = [marker for marker in config.blocked_markers if marker.casefold() in lowered]
    events: list[str] = []
    if matched:
        events.append("prompt_injection_blocked")
    redacted = redact_pii(normalized)
    if redacted != normalized:
        events.append("pii_redacted_before_model_and_storage")
    return InputInspection(
        normalized=normalized,
        redacted=redacted,
        blocked=bool(matched),
        events=tuple(events),
    )


def constrain_output(text: str, config: GuardrailConfig) -> tuple[str, list[str]]:
    events: list[str] = []
    normalized = normalize_text(text)
    safe = redact_pii(normalized)
    if safe != normalized:
        events.append("output_pii_redacted")
    if len(safe) > config.maximum_answer_characters:
        safe = safe[: config.maximum_answer_characters - 3].rstrip() + "..."
        events.append("answer_length_limited")
    return safe, events
