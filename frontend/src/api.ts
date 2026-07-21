import { parseAssistantResponse } from "./flow";
import type { ChatRequest, ChatResponse } from "./types";

export async function sendChatMessage(
  apiBase: string,
  token: string,
  payload: ChatRequest,
  fetcher: typeof fetch = fetch
): Promise<ChatResponse> {
  if (!token.trim()) {
    throw new Error("A bearer token is required.");
  }
  const response = await fetcher(`${apiBase.replace(/\/$/, "")}/api/v1/chat/messages`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token.trim()}`,
      "Content-Type": "application/json"
    },
    body: JSON.stringify(payload)
  });
  if (!response.ok) {
    let detail = `Request failed with HTTP ${response.status}`;
    try {
      const body = (await response.json()) as { detail?: string };
      if (body.detail) detail = body.detail;
    } catch {
      // Retain the status-based error when the body is not JSON.
    }
    throw new Error(detail);
  }
  return parseAssistantResponse(await response.json());
}
