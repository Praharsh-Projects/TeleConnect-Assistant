from prometheus_client import Counter, Histogram

REQUESTS = Counter(
    "teleconnect_requests_total",
    "Conversational requests processed",
    ("channel", "intent", "provider"),
)
GUARDRAILS = Counter(
    "teleconnect_guardrail_events_total",
    "Guardrail events emitted",
    ("event",),
)
LATENCY = Histogram(
    "teleconnect_orchestration_seconds",
    "Conversation orchestration latency",
    ("channel",),
    buckets=(0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0, 30.0),
)
