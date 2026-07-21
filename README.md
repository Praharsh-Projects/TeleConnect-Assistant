# TeleConnect Assistant

[![Conversational AI quality gates](https://github.com/Praharsh-Projects/TeleConnect-Assistant/actions/workflows/quality.yml/badge.svg)](https://github.com/Praharsh-Projects/TeleConnect-Assistant/actions/workflows/quality.yml)

TeleConnect Assistant is an integration workbench for customer-support chat and voice flows. It combines deterministic NLU, source-aware retrieval, an optional local LLM provider, policy-gated tool execution, OAuth2-protected REST APIs, signed telephony webhooks, and a TypeScript operator client.

The repository is designed for technical discovery, implementation, test/UAT rehearsal, and architecture review. It is not a production customer deployment.

## System behavior

```mermaid
flowchart LR
  Web[TypeScript operator client\nBrowser STT and TTS] -->|OAuth2 + JSON| API[FastAPI conversation API]
  Tel[Telephony provider\nSTT Gather + TTS Say] -->|Signed webhook| Voice[Voice adapter]
  Voice --> Orchestrator
  API --> Orchestrator[Hybrid conversation orchestrator]
  Orchestrator --> Guardrails[Input/output guardrails]
  Orchestrator --> NLU[Deterministic NLU + slots]
  Orchestrator --> RAG[SQLite FTS RAG + citations]
  Orchestrator --> LLM[Deterministic or Ollama provider]
  Orchestrator --> Tools[Policy-gated support-ticket tool]
  Orchestrator --> SQL[(Conversation and audit SQL)]
  Orchestrator --> Metrics[Structured logs + Prometheus metrics]
```

## Implemented capabilities

- Versioned REST endpoints for chat, history, knowledge reload, health, readiness, and metrics
- OAuth2 client-credentials token flow with signed JWT bearer tokens
- Hybrid NLU and RAG routing with intent/slot extraction, Markdown knowledge chunking, SQLite FTS5 retrieval, source identifiers, and grounded fallback behavior
- Versioned YAML prompts, retrieval policy, prompt-injection checks, PII redaction, answer-length limits, tool allow-listing, and provider fallback
- Optional Ollama integration; the deterministic provider keeps CI and test environments reproducible
- Policy-gated support-ticket action that hashes account identifiers before persistence
- Twilio-compatible incoming, speech-turn, and status webhooks with HMAC signature verification and TwiML `<Gather>`/`<Say>` STT/TTS configuration
- React/TypeScript operator client with JSON validation/transformation, bearer authentication, and browser Web Speech input/output
- Structured request logs, correlation IDs, liveness/readiness checks, and Prometheus counters/histograms
- Environment-specific configuration examples for development, UAT, and production release review

## Local setup

Prerequisites: Python 3.12, `uv`, Node.js 24, and npm.

```bash
make install
make verify
make run
```

In a second terminal, obtain a development token:

```bash
curl -sS -X POST http://localhost:8000/oauth/token \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  --data-urlencode 'grant_type=client_credentials' \
  --data-urlencode 'client_id=teleconnect-local-client' \
  --data-urlencode 'client_secret=teleconnect-local-secret'
```

Send a grounded chat request with the returned token:

```bash
curl -sS -X POST http://localhost:8000/api/v1/chat/messages \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer REPLACE_WITH_TOKEN' \
  -d '{"session_id":"readme-1","message":"When does a postpaid downgrade take effect?","locale":"en-US"}'
```

Run the TypeScript client:

```bash
cd frontend
npm run dev -- --host 0.0.0.0
```

Open `http://localhost:5173`, paste the token, and use typed or browser speech input. Browser speech support varies by browser and OS.

## Local LLM path

The default provider is deterministic. To use Ollama through the API:

```bash
TELECONNECT_LLM_PROVIDER=ollama \
TELECONNECT_OLLAMA_MODEL=qwen2.5:7b-instruct \
make run
```

The standalone adapter smoke check is:

```bash
.venv/bin/python -m scripts.ollama_smoke --model qwen2.5:7b-instruct
```

No remote model credentials are required for this path.

## Verification

```bash
make verify
```

The quality workflow runs:

- Python formatting, linting, MyPy, tests, branch coverage, deterministic conversation evaluation, and dependency audit
- TypeScript type checking, 18 flow/API/speech tests, Vite production build, and npm audit
- Backend and frontend container builds

The committed evaluation covers 12 billing, plan, coverage, support, tool, guardrail, and unsupported-domain cases. Exact results are recorded in [`evaluation/results.json`](evaluation/results.json) after verification.

## Documentation

- [Architecture and data flows](docs/architecture.md)
- [API and integration contract](docs/api.md)
- [Voice, STT/TTS, and telephony adapter](docs/voice-and-telephony.md)
- [Security and guardrails](docs/security-and-guardrails.md)
- [Development, UAT, and production deployment approach](docs/deployment.md)
- [Evaluation strategy](docs/evaluation.md)
- [Verification record and current boundaries](docs/verification.md)

## Repository layout

```text
backend/          FastAPI APIs, orchestration, RAG, authentication, tools, telephony
config/           Versioned prompt, voice, guardrail, and environment YAML
docs/             Architecture, API, security, voice, deployment, and evaluation notes
evaluation/       Reproducible conversational cases and measured results
frontend/         React/TypeScript operator client and Web Speech controls
knowledge_base/   Approved support content used by retrieval
scripts/          Evaluation and live local-LLM smoke commands
tests/            Backend unit, API, security, tool, LLM, and telephony tests
```

## Current boundaries

- The telephony adapter and signatures are fully tested against recorded-style webhook payloads; no external phone call has been placed from this repository.
- TwiML delegates speech recognition and synthesis to the configured telephony provider. Browser speech uses the Web Speech API. Provider accuracy, latency, voice quality, and cost require a credentialed UAT exercise.
- OAuth tokens are issued by the local service for integration testing. Enterprise deployment should validate JWTs from the organization identity provider and rotate secrets through a managed secret store.
- The support-ticket tool writes to local SQL storage. A production CRM or ticketing adapter is an explicit integration extension.
- Container builds run in GitHub Actions because Docker is not required for the local Python/TypeScript verification path.
