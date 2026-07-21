import type { ChatRequest, ChatResponse, TranscriptItem } from "./types";

export class FlowValidationError extends Error {}

export function normalizeUserMessage(value: string): string {
  const normalized = value.normalize("NFKC").replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F]/g, " ");
  return normalized.replace(/\s+/g, " ").trim();
}

export function buildChatPayload(sessionId: string, message: string, locale = "en-US"): ChatRequest {
  const normalizedMessage = normalizeUserMessage(message);
  const normalizedSession = sessionId.trim();
  if (!/^[A-Za-z0-9._:-]{1,128}$/.test(normalizedSession)) {
    throw new FlowValidationError("Session ID must use letters, numbers, dots, colons, underscores, or hyphens.");
  }
  if (normalizedMessage.length === 0 || normalizedMessage.length > 4000) {
    throw new FlowValidationError("Message must contain between 1 and 4000 characters.");
  }
  if (!/^[a-z]{2}(?:-[A-Z]{2})?$/.test(locale)) {
    throw new FlowValidationError("Locale must use a language or language-region code.");
  }
  return { session_id: normalizedSession, message: normalizedMessage, locale };
}

export function mapAssistantResponse(response: ChatResponse): TranscriptItem {
  const evidence = response.citations.map((citation) => citation.evidence_id).join(", ") || "none";
  const guardrails = response.guardrail_events.join(", ") || "none";
  return {
    id: response.request_id,
    role: "assistant",
    text: response.answer,
    metadata: `${response.intent} | ${response.provider} | ${response.latency_ms.toFixed(2)} ms | evidence: ${evidence} | guardrails: ${guardrails}`
  };
}

export function parseAssistantResponse(value: unknown): ChatResponse {
  if (!value || typeof value !== "object") {
    throw new FlowValidationError("Assistant payload is not an object.");
  }
  const candidate = value as Partial<ChatResponse>;
  if (
    typeof candidate.request_id !== "string" ||
    typeof candidate.answer !== "string" ||
    typeof candidate.intent !== "string" ||
    typeof candidate.provider !== "string" ||
    typeof candidate.latency_ms !== "number" ||
    !Array.isArray(candidate.citations) ||
    !Array.isArray(candidate.guardrail_events) ||
    !Array.isArray(candidate.tool_events)
  ) {
    throw new FlowValidationError("Assistant payload is missing required fields.");
  }
  return candidate as ChatResponse;
}
