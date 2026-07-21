# Security and guardrails

## Controls implemented

| Risk | Control | Evidence |
|---|---|---|
| Unauthenticated client traffic | OAuth2 client-credentials token endpoint and JWT audience/issuer/expiry validation | `backend/auth.py`, auth/API tests |
| Forged telephony callback | Constant-time HMAC signature verification over URL and form fields | `backend/telephony.py`, telephony tests |
| Prompt injection | Unicode normalization and configured marker detection before retrieval/model access | `backend/guardrails.py`, guardrail/API tests |
| PII propagation | Email, phone, and account redaction before model input and conversation storage | guardrail and history tests |
| Unbounded model output | Configured maximum answer length and post-generation redaction | guardrail tests |
| Hallucinated actions | LLM provider has no database/tool handle; application policy checks intent and required slots | `backend/tools.py`, tool tests |
| Knowledge escape | Retrieval reads only the versioned approved knowledge file; responses expose source IDs | knowledge, API, and evaluation tests |
| Provider failure | Typed provider errors trigger a grounded deterministic fallback and audit event | LLM/fallback tests |
| Secret leakage in repository | Secrets are environment values; `.env` is ignored; examples use local-only values | `.env.example`, deployment notes |
| Missing operational trace | Request IDs, structured logs, provider/intent metadata, guardrail counters, and latency histograms | middleware, `/metrics`, API tests |

## Known limitations

- Marker detection is a bounded first-line control, not a complete adversarial classifier.
- The development JWT issuer is not a replacement for managed enterprise identity, key rotation, or granular authorization.
- PII patterns cover common email, phone, and account formats; organization-specific entity detection should be added before production.
- Retrieval content is trusted because it is version-controlled. A production ingestion pipeline needs document authorization, malware checks, provenance, and approval states.
- A support ticket is written locally. CRM permissions, idempotency, retry/dead-letter handling, and human approval must be defined with the target integration.
