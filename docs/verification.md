# Verification record

Verification date: 2026-07-21

## Local quality gate

Command:

```bash
make verify
```

Results:

- Ruff formatting check: passed
- Ruff lint: passed
- MyPy: passed for 22 backend source files
- Backend tests: 80 passed
- Backend measured branch coverage: 99.18 percent, above the enforced 85 percent gate
- Conversational evaluation: 12 of 12 cases passed all declared intent, evidence, guardrail, and tool checks
- Frontend TypeScript tests: 18 passed
- TypeScript type check: passed
- Vite production build: passed
- Python dependency audit: no known vulnerabilities
- npm audit at high severity: zero vulnerabilities

## Live local LLM adapter

Command:

```bash
.venv/bin/python -m scripts.ollama_smoke --model qwen2.5:7b-instruct
```

Result: the installed Ollama model returned an answer grounded in the supplied plan evidence and retained the required `[kb-data-plans]` citation. This verifies the real HTTP adapter path without claiming a managed production model deployment.

## Browser and API integration

The React/TypeScript client was exercised against the running FastAPI service with a real locally issued OAuth2 bearer token. The request completed with intent `data_plan_query`, provider `deterministic-grounded`, and evidence `kb-data-plans` visible in the operator transcript.

The visual review found and fixed a header overflow and a localhost/127.0.0.1 CORS mismatch. The final desktop rendering had no clipping or horizontal overflow, the authenticated conversation completed, and the browser console contained no warnings or errors.

## Container boundary

Docker is not installed in the local environment. The repository therefore treats the GitHub Actions backend/frontend container-build job as the independent container verification gate. Local Python and TypeScript verification does not imply that a container build passed remotely.

## External integration boundary

Signed webhook payloads, TwiML speech input/output configuration, locale fallback, voice-turn orchestration, and status callbacks are automated and passing. A live external phone call, enterprise identity-provider connection, managed CRM write, and provider-specific STT/TTS accuracy/latency/cost exercise require credentials and UAT infrastructure and are not claimed.
