import { buildChatPayload, FlowValidationError, mapAssistantResponse, normalizeUserMessage, parseAssistantResponse } from "./flow";
import type { ChatResponse } from "./types";

const response: ChatResponse = {
  request_id: "req-1",
  session_id: "session-1",
  channel: "chat",
  intent: "billing_inquiry",
  answer: "Use the billing process [kb-billing].",
  citations: [{ evidence_id: "kb-billing", title: "Billing", source: "kb.md", snippet: "Billing", relevance: 0.9 }],
  guardrail_events: ["pii_redacted_before_model_and_storage"],
  tool_events: [],
  provider: "deterministic-grounded",
  prompt_version: "v1",
  latency_ms: 12.34
};

test("normalizes flow text", () => {
  expect(normalizeUserMessage("  hello\u0000   world ")).toBe("hello world");
});

test("builds a validated JSON payload", () => {
  expect(buildChatPayload("session-1", "  Billing help  ")).toEqual({
    session_id: "session-1",
    message: "Billing help",
    locale: "en-US"
  });
});

test.each([
  ["bad session", "hello", "en-US"],
  ["valid-session", "", "en-US"],
  ["valid-session", "hello", "english"]
])("rejects invalid flow input", (session, message, locale) => {
  expect(() => buildChatPayload(session, message, locale)).toThrow(FlowValidationError);
});

test("maps response metadata for operator review", () => {
  const mapped = mapAssistantResponse(response);
  expect(mapped.text).toContain("kb-billing");
  expect(mapped.metadata).toContain("billing_inquiry");
  expect(mapped.metadata).toContain("pii_redacted");
});

test("parses a complete assistant payload", () => {
  expect(parseAssistantResponse(response)).toEqual(response);
});

test.each([null, "text", {}, { request_id: "req-1" }])("rejects incomplete assistant payload", (payload) => {
  expect(() => parseAssistantResponse(payload)).toThrow(FlowValidationError);
});
