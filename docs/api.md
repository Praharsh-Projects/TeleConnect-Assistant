# API and integration contract

Interactive OpenAPI documentation is available at `/docs` while the service is running.

## Authentication

`POST /oauth/token` accepts form fields `grant_type=client_credentials`, `client_id`, and `client_secret`. It returns an HS256 JWT for local integration testing. Protected endpoints require `Authorization: Bearer <token>`.

Production deployments should replace local token issuance with the enterprise identity provider while retaining audience, issuer, expiry, and scope validation.

## Chat

`POST /api/v1/chat/messages`

```json
{
  "session_id": "uat-session-42",
  "message": "Internet is not working; open a support ticket for account 12345678",
  "locale": "en-US"
}
```

The response contains:

- correlation/request ID and session/channel fields
- selected NLU intent and extracted slots
- answer and approved knowledge citations
- emitted guardrail events
- policy-gated tool decisions and references
- provider, prompt version, and measured orchestration latency

## History and knowledge

- `GET /api/v1/history/{session_id}` returns redacted audit history.
- `POST /api/v1/knowledge/reload` rebuilds the approved Markdown index and requires a bearer token.

## Operations

- `GET /health/live` is a process liveness check.
- `GET /health/ready` confirms knowledge availability and reports the configured provider.
- `GET /metrics` exposes Prometheus counters and latency histograms.

## Telephony

- `POST /api/v1/voice/twilio/incoming`
- `POST /api/v1/voice/twilio/turn`
- `POST /api/v1/voice/twilio/status`

These routes accept provider form payloads and require `X-Twilio-Signature`. They are not protected by the OAuth bearer flow because provider webhook authentication uses a separate trust boundary.

## Error behavior

- `400`: unsupported OAuth grant
- `401`: missing/invalid bearer token, client credentials, or webhook signature
- `422`: invalid JSON/form fields or missing speech transcript
- LLM provider failures do not expose provider errors to the client; the orchestrator records `llm_provider_fallback` and uses the grounded deterministic provider.
