import { sendChatMessage } from "./api";
import type { ChatResponse } from "./types";

const responseBody: ChatResponse = {
  request_id: "req-1",
  session_id: "session-1",
  channel: "chat",
  intent: "coverage_check",
  answer: "Coverage answer",
  citations: [],
  guardrail_events: [],
  tool_events: [],
  provider: "deterministic-grounded",
  prompt_version: "v1",
  latency_ms: 2
};

test("sends bearer-authenticated JSON", async () => {
  const fetcher = vi.fn<typeof fetch>().mockResolvedValue(
    new Response(JSON.stringify(responseBody), { status: 200, headers: { "Content-Type": "application/json" } })
  );
  const result = await sendChatMessage(
    "http://api.test/",
    "token-1",
    { session_id: "session-1", message: "coverage", locale: "en-US" },
    fetcher
  );
  expect(result.intent).toBe("coverage_check");
  expect(fetcher).toHaveBeenCalledWith(
    "http://api.test/api/v1/chat/messages",
    expect.objectContaining({ headers: expect.objectContaining({ Authorization: "Bearer token-1" }) })
  );
});

test("rejects a missing token before network activity", async () => {
  const fetcher = vi.fn<typeof fetch>();
  await expect(
    sendChatMessage("http://api.test", "", { session_id: "s", message: "hello", locale: "en-US" }, fetcher)
  ).rejects.toThrow("bearer token");
  expect(fetcher).not.toHaveBeenCalled();
});

test("surfaces API problem details", async () => {
  const fetcher = vi.fn<typeof fetch>().mockResolvedValue(
    new Response(JSON.stringify({ detail: "invalid bearer token" }), { status: 401 })
  );
  await expect(
    sendChatMessage("http://api.test", "bad", { session_id: "s", message: "hello", locale: "en-US" }, fetcher)
  ).rejects.toThrow("invalid bearer token");
});
