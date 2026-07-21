INTENT_KEYWORDS = {
    "billing_inquiry": ["bill", "billing", "invoice", "charge", "charged", "refund", "payment"],
    "data_plan_query": ["data", "plan", "gb", "upgrade", "downgrade", "bundle", "prepaid", "postpaid"],
    "coverage_check": ["coverage", "signal", "network", "5g", "4g", "roaming", "outage"],
    "technical_support": ["not working", "slow", "issue", "problem", "cannot", "can't", "error", "support"],
}


def classify_intent(text: str) -> str:
    lowered = text.lower()
    scores = {intent: 0 for intent in INTENT_KEYWORDS}

    for intent, keywords in INTENT_KEYWORDS.items():
        for keyword in keywords:
            if keyword in lowered:
                scores[intent] += 1

    best_intent = max(scores, key=lambda candidate: scores[candidate])
    return best_intent if scores[best_intent] > 0 else "general_query"
