# Development, UAT, and production deployment approach

## Environments

| Environment | Purpose | Provider | Required gate |
|---|---|---|---|
| Development | Local API/client integration and deterministic testing | Deterministic; optional local Ollama | Formatting, static checks, tests, evaluation |
| UAT | Credentialed identity, telephony, language, latency, and business-conversation rehearsal | Selected local/managed provider | Regression, security review, signed webhook and representative speech checks |
| Production | Approved customer-support workload | Externally configured | Change approval, managed secrets, rollback, monitoring and data-governance sign-off |

Non-secret examples live in `config/environments/*.yaml`; runtime settings use `TELECONNECT_*` environment variables.

## Build and release

GitHub Actions runs independent backend, frontend, and container jobs. The workflow does not deploy automatically. A releaser should promote the immutable container digest only after UAT evidence and configuration review.

Required production changes:

- replace local OAuth issuer with the enterprise identity provider/JWKS validation
- provide secrets through a managed secret store and rotate defaults
- use a managed SQL database with migrations, retention, encryption, backup, and recovery procedures
- configure the approved public webhook URL and provider secret
- configure the approved LLM/STT/TTS providers, network egress, residency, and retention policy
- connect Prometheus/log output to monitored dashboards and alerts

## Rollout and rollback

1. Apply database migrations before traffic shift and verify readiness.
2. Deploy to a no-traffic or canary target.
3. Run protected chat and signed voice smoke scenarios.
4. Compare error, guardrail, fallback, retrieval, and latency metrics.
5. Shift traffic gradually.
6. Roll back to the prior image/config when error, fallback, or latency thresholds breach the release policy.

Prompt and retrieval configuration versions are returned in API responses so a failing conversation can be traced to the deployed policy.

## Local container path

```bash
cp .env.example .env
docker compose up --build
```

Backend: `http://localhost:8000`; operator client: `http://localhost:5173`.

Local Docker was not required for the direct Python/TypeScript checks. Container build verification is delegated to the GitHub Actions runner and must be green before publication evidence is considered complete.
