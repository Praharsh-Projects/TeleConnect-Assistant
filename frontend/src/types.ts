export type Channel = "chat" | "voice";

export interface ChatRequest {
  session_id: string;
  message: string;
  locale: string;
}

export interface Citation {
  evidence_id: string;
  title: string;
  source: string;
  snippet: string;
  relevance: number;
}

export interface ToolEvent {
  tool: string;
  status: "executed" | "needs_input" | "denied";
  reference: string | null;
  detail: string;
}

export interface ChatResponse {
  request_id: string;
  session_id: string;
  channel: Channel;
  intent: string;
  answer: string;
  citations: Citation[];
  guardrail_events: string[];
  tool_events: ToolEvent[];
  provider: string;
  prompt_version: string;
  latency_ms: number;
}

export interface TranscriptItem {
  id: string;
  role: "user" | "assistant" | "system";
  text: string;
  metadata?: string;
}
