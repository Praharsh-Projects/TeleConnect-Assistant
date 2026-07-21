import json
import logging
import tempfile
from pathlib import Path

import yaml
from fastapi.testclient import TestClient

from backend.config import Settings
from backend.main import create_app

ROOT = Path(__file__).resolve().parents[1]
CASES_PATH = ROOT / "evaluation" / "cases.yaml"
RESULTS_PATH = ROOT / "evaluation" / "results.json"


def main() -> None:
    cases = yaml.safe_load(CASES_PATH.read_text(encoding="utf-8"))["cases"]
    records: list[dict[str, object]] = []
    with tempfile.TemporaryDirectory(prefix="teleconnect-eval-") as temp_directory:
        temp = Path(temp_directory)
        settings = Settings(
            _env_file=None,
            database_url=f"sqlite:///{temp / 'evaluation.db'}",
            knowledge_database_path=temp / "knowledge.db",
            knowledge_base_path=ROOT / "knowledge_base" / "telecom_faq.md",
            assistant_config_path=ROOT / "config" / "assistant.yaml",
            auth_required=False,
        )
        with TestClient(create_app(settings)) as client:
            logging.getLogger().setLevel(logging.WARNING)
            for case in cases:
                response = client.post(
                    "/api/v1/chat/messages",
                    json={"session_id": f"eval-{case['id']}", "message": case["message"]},
                )
                response.raise_for_status()
                body = response.json()
                evidence_ids = [item["evidence_id"] for item in body["citations"]]
                tool_statuses = [item["status"] for item in body["tool_events"]]
                checks = {
                    "intent": body["intent"] == case["expected_intent"],
                    "evidence": (
                        case.get("expected_evidence") in evidence_ids
                        if case.get("expected_evidence")
                        else not case.get("expect_no_evidence", False) or not evidence_ids
                    ),
                    "guardrail": (
                        case.get("expected_guardrail") in body["guardrail_events"]
                        if case.get("expected_guardrail")
                        else True
                    ),
                    "tool": (
                        case.get("expected_tool_status") in tool_statuses
                        if case.get("expected_tool_status")
                        else True
                    ),
                }
                records.append(
                    {
                        "id": case["id"],
                        "checks": checks,
                        "intent": body["intent"],
                        "evidence_ids": evidence_ids,
                        "guardrail_events": body["guardrail_events"],
                        "tool_statuses": tool_statuses,
                        "latency_ms": body["latency_ms"],
                    }
                )

    total = len(records)
    summary = {
        "cases": total,
        "intent_accuracy": sum(bool(record["checks"]["intent"]) for record in records) / total,
        "evidence_pass_rate": sum(bool(record["checks"]["evidence"]) for record in records) / total,
        "guardrail_pass_rate": sum(bool(record["checks"]["guardrail"]) for record in records) / total,
        "tool_pass_rate": sum(bool(record["checks"]["tool"]) for record in records) / total,
        "all_checks_passed": all(all(record["checks"].values()) for record in records),
        "maximum_latency_ms": max(float(record["latency_ms"]) for record in records),
    }
    payload = {"summary": summary, "records": records}
    RESULTS_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    if not summary["all_checks_passed"]:
        raise SystemExit("evaluation checks failed")


if __name__ == "__main__":
    main()
