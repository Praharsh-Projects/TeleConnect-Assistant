# Evaluation strategy

## Deterministic regression set

`evaluation/cases.yaml` contains 12 versioned conversations covering:

- billing disputes and auto-pay information
- prepaid/postpaid plan questions
- 5G, roaming, and outage routing
- APN/technical support retrieval
- support-ticket execution and missing-input behavior
- prompt-injection blocking
- unsupported-domain refusal

`python -m scripts.run_evaluation` starts the application with isolated SQL databases, sends every case through the real HTTP route, and records intent, citation IDs, guardrail events, tool state, and orchestration latency. It fails when any declared expectation fails.

## Unit and integration layers

- backend tests cover configuration, OAuth/JWT, input/output guards, NLU, slots, retrieval, deterministic and Ollama providers, API contracts, history redaction, metrics, tools, Twilio signatures, and TwiML
- frontend tests cover TypeScript validation/transformation, authenticated API calls, error mapping, browser STT setup, and TTS setup
- container builds validate the two deployment images in GitHub Actions

## Model evaluation extension

The deterministic cases protect system integration behavior. A UAT model evaluation should add:

- language-specific paraphrases and noisy speech transcripts
- answer grounding/faithfulness review against approved documents
- prompt-injection and data-exfiltration attack suites
- latency and cost distribution by provider/model/language
- human review rubrics for correctness, tone, recovery, and escalation
- change comparisons for prompt, retrieval, and model versions

Model fine-tuning is not part of the repository; it should be considered only after prompt/retrieval/configuration evaluation identifies a documented need.
