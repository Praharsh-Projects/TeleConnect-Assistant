# Architecture and data flows

## Goals

The service separates conversational policy from channel adapters. Chat clients use OAuth2-protected JSON, telephony providers use signed form webhooks, and both channels enter one orchestration path. This keeps prompt, retrieval, tool, and logging behavior consistent across channels.

## Component boundaries

| Component | Responsibility | Explicit non-responsibility |
|---|---|---|
| REST API | Validate JSON contracts and bearer tokens | Prompt construction and tool decisions |
| Telephony adapter | Verify signatures and map speech webhooks to/from TwiML | Speech-model implementation |
| Guardrails | Normalize input, detect configured injection markers, redact PII, constrain output | Domain answer generation |
| NLU and slots | Select a support intent and extract bounded entities | Generative response writing |
| Knowledge base | Convert approved Markdown sections to SQLite FTS5 chunks and return citations | Open-web retrieval |
| LLM provider | Generate from the approved prompt/context contract | Direct tool execution or database access |
| Tool registry | Enforce intent and input preconditions before a support-ticket write | Autonomous unrestricted actions |
| Persistence | Store redacted conversation/audit rows and hashed ticket account identifiers | Raw secret or account storage |
| Observability | Correlation IDs, structured logs, counters, guardrail counts, latency histograms | External alert routing |

## Chat sequence

```mermaid
sequenceDiagram
  participant C as Client
  participant A as OAuth token endpoint
  participant API as Chat API
  participant O as Orchestrator
  participant K as SQLite FTS knowledge
  participant L as LLM or deterministic provider
  participant D as Audit SQL

  C->>A: client_credentials
  A-->>C: signed JWT
  C->>API: JSON + Bearer token
  API->>O: validated message + request ID
  O->>O: normalize, redact, guardrail, NLU, slots
  O->>K: query approved knowledge
  K-->>O: citations
  O->>L: versioned prompt + redacted input + citations
  L-->>O: answer
  O->>D: redacted audit row and tool event
  O-->>API: answer + citations + policy metadata
  API-->>C: typed JSON response
```

## Voice sequence

```mermaid
sequenceDiagram
  participant P as Telephony provider
  participant V as Signed voice webhook
  participant O as Orchestrator

  P->>V: incoming call form + signature
  V->>V: HMAC-SHA1 signature validation
  V-->>P: TwiML Gather speech/DTMF + Say
  P->>V: SpeechResult + signature
  V->>O: transcript through shared policy path
  O-->>V: grounded answer
  V-->>P: TwiML Say + next Gather
```

## Architecture choices

- SQLite FTS5 provides a deterministic, inspectable retrieval path that works without network/model downloads. A vector store can replace the `KnowledgeBase` boundary when semantic retrieval is required.
- The LLM never owns tool execution. It receives approved context; deterministic application code decides whether a tool may run.
- Local OAuth client credentials make the full API contract testable. External identity-provider validation belongs at the authentication boundary in production.
- Configuration is split between non-secret versioned YAML and secret/environment values.
