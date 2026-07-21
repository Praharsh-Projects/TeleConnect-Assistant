import { FormEvent, useMemo, useState } from "react";

import { sendChatMessage } from "../api";
import { buildChatPayload, FlowValidationError, mapAssistantResponse } from "../flow";
import { speakText, speechInputSupported, startSpeechInput } from "../speech";
import type { TranscriptItem } from "../types";

const apiBase = import.meta.env.VITE_API_BASE_URL || `${window.location.protocol}//${window.location.hostname}:8000`;

export default function ChatInterface() {
  const [sessionId] = useState(() => `session-${crypto.randomUUID().slice(0, 8)}`);
  const [token, setToken] = useState("");
  const [message, setMessage] = useState("");
  const [messages, setMessages] = useState<TranscriptItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [autoSpeak, setAutoSpeak] = useState(false);
  const speechAvailable = useMemo(() => speechInputSupported(), []);

  const sendMessage = async (event: FormEvent) => {
    event.preventDefault();
    setError("");
    try {
      const payload = buildChatPayload(sessionId, message);
      const userItem: TranscriptItem = {
        id: crypto.randomUUID(),
        role: "user",
        text: payload.message
      };
      setMessages((previous) => [...previous, userItem]);
      setMessage("");
      setLoading(true);
      const response = await sendChatMessage(apiBase, token, payload);
      setMessages((previous) => [...previous, mapAssistantResponse(response)]);
      if (autoSpeak) speakText(response.answer, payload.locale);
    } catch (caught) {
      const detail = caught instanceof FlowValidationError || caught instanceof Error ? caught.message : "Request failed.";
      setError(detail);
    } finally {
      setLoading(false);
    }
  };

  const beginSpeech = () => {
    setError("");
    const recognition = startSpeechInput(
      (transcript) => setMessage(transcript),
      (detail) => setError(detail)
    );
    if (!recognition) setError("Speech recognition is not available in this browser.");
  };

  return (
    <section className="workbench">
      <aside className="control-panel">
        <h2>Connection</h2>
        <label htmlFor="token">OAuth2 bearer token</label>
        <textarea
          id="token"
          value={token}
          onChange={(event) => setToken(event.target.value)}
          placeholder="Paste a token from POST /oauth/token"
          rows={4}
          spellCheck={false}
        />
        <p className="hint">The token stays in browser memory and is not persisted.</p>
        <dl>
          <div><dt>API</dt><dd>{apiBase}</dd></div>
          <div><dt>Session</dt><dd>{sessionId}</dd></div>
        </dl>
        <label className="toggle">
          <input type="checkbox" checked={autoSpeak} onChange={(event) => setAutoSpeak(event.target.checked)} />
          Speak assistant responses
        </label>
      </aside>

      <div className="chat-panel">
        <div className="messages" aria-live="polite">
          {messages.length === 0 ? (
            <div className="empty-state">
              <strong>Try an auditable support flow</strong>
              <p>Ask about billing, plans, coverage, roaming, or request a support ticket with an account ID.</p>
            </div>
          ) : null}
          {messages.map((item) => (
            <article key={item.id} className={`bubble ${item.role}`}>
              <strong>{item.role === "user" ? "You" : "Assistant"}</strong>
              <p>{item.text}</p>
              {item.metadata ? <small>{item.metadata}</small> : null}
            </article>
          ))}
        </div>

        {error ? <p className="error" role="alert">{error}</p> : null}

        <form onSubmit={sendMessage} className="composer">
          <label htmlFor="message" className="sr-only">Support message</label>
          <textarea
            id="message"
            value={message}
            onChange={(event) => setMessage(event.target.value)}
            placeholder="Ask a support question"
            rows={3}
          />
          <div className="actions">
            <button type="button" className="secondary" onClick={beginSpeech} disabled={!speechAvailable || loading}>
              {speechAvailable ? "Use microphone" : "Speech unavailable"}
            </button>
            <button type="submit" disabled={loading}>{loading ? "Processing..." : "Send securely"}</button>
          </div>
        </form>
      </div>
    </section>
  );
}
