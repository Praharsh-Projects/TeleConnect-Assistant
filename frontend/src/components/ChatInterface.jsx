import { useState } from "react";

const apiBase = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export default function ChatInterface() {
  const [sessionId] = useState(() => `session-${Math.random().toString(36).slice(2, 10)}`);
  const [message, setMessage] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);

  const sendMessage = async (event) => {
    event.preventDefault();
    if (!message.trim()) return;

    const userMessage = message.trim();
    setMessages((prev) => [...prev, { role: "user", text: userMessage }]);
    setMessage("");
    setLoading(true);

    try {
      const response = await fetch(`${apiBase}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: sessionId, message: userMessage })
      });
      const data = await response.json();
      const botText = `${data.response}\n\nIntent: ${data.intent}`;
      setMessages((prev) => [...prev, { role: "bot", text: botText }]);
    } catch (error) {
      setMessages((prev) => [...prev, { role: "bot", text: "Backend not reachable." }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="chat-shell">
      <div className="session">Session: {sessionId}</div>
      <div className="messages">
        {messages.length === 0 ? <p className="placeholder">Start by asking about billing, data plans, coverage, or support.</p> : null}
        {messages.map((item, index) => (
          <article key={`${item.role}-${index}`} className={`bubble ${item.role}`}>
            <strong>{item.role === "user" ? "You" : "Assistant"}</strong>
            <p>{item.text}</p>
          </article>
        ))}
      </div>
      <form onSubmit={sendMessage} className="composer">
        <input
          value={message}
          onChange={(event) => setMessage(event.target.value)}
          placeholder="Type your telecom query"
        />
        <button type="submit" disabled={loading}>{loading ? "Sending..." : "Send"}</button>
      </form>
    </section>
  );
}
