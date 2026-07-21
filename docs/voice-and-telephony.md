# Voice, STT/TTS, and telephony adapter

## Implemented provider contract

The voice adapter implements a Twilio-compatible webhook flow:

1. Verify the provider signature over the public URL and sorted form parameters.
2. Return TwiML `<Gather input="speech dtmf">` with configured locale and speech timeout.
3. Receive `SpeechResult` and `CallSid` on the turn webhook.
4. Process the transcript through the same guardrail/NLU/RAG/tool orchestrator used by chat.
5. Return the grounded answer with TwiML `<Say>` and another `<Gather>`.
6. Accept signed call-status callbacks.

`config/assistant.yaml` currently permits `en-US`, `en-GB`, and `sv-SE`, uses the provider voice `alice`, and falls back to `en-US` for unsupported locale input.

## Browser speech path

The TypeScript client detects `SpeechRecognition`/`webkitSpeechRecognition` for STT input and uses `speechSynthesis` for TTS output. Text remains visible so an operator can review the transcript, citation IDs, provider, guardrail events, and latency.

## UAT selection checklist

Before selecting a production STT/TTS combination, measure with representative languages and phone conditions:

- word/intent accuracy for names, account vocabulary, noise, accents, and interruption
- first-token and end-to-end latency at p50/p95
- supported locales, voice naturalness, barge-in, and DTMF fallback
- per-minute and synthesis-character cost
- data residency, retention, redaction, and consent requirements
- telephony codec compatibility and provider failure behavior

## Verification boundary

Automated tests validate signature acceptance/rejection, locale fallback, incoming TwiML, speech-turn orchestration, TTS output markup, repeated gather flow, and status callbacks. A live phone call and provider-specific accuracy/latency/cost measurement require external credentials and are not claimed by this repository.
