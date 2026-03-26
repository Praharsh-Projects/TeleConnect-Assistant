import pytest

from backend.intent import classify_intent


@pytest.mark.parametrize(
    "text,expected",
    [
        ("Why is my bill so high this month?", "billing_inquiry"),
        ("I need invoice details", "billing_inquiry"),
        ("Can I get a refund for this charge?", "billing_inquiry"),
        ("Help me with payment issue", "billing_inquiry"),
        ("Show me data plans", "data_plan_query"),
        ("Can I upgrade my plan?", "data_plan_query"),
        ("Need 25GB bundle", "data_plan_query"),
        ("prepaid to postpaid switch", "data_plan_query"),
        ("Do you have 5G in Stockholm?", "coverage_check"),
        ("Signal is weak in my area", "coverage_check"),
        ("Is there an outage?", "coverage_check"),
        ("How is roaming coverage in Spain?", "coverage_check"),
        ("My internet is not working", "technical_support"),
        ("I cannot make calls", "technical_support"),
        ("There is an error on the app", "technical_support"),
        ("Support needed for sim activation", "technical_support"),
        ("Hello there", "general_query"),
        ("What is your office timing?", "general_query"),
        ("Thanks", "general_query"),
        ("Good morning", "general_query"),
        ("billing invoice charge", "billing_inquiry"),
        ("network coverage signal", "coverage_check"),
        ("data upgrade unlimited", "data_plan_query"),
        ("issue problem support", "technical_support"),
    ],
)
def test_intent_classification(text: str, expected: str) -> None:
    assert classify_intent(text) == expected
