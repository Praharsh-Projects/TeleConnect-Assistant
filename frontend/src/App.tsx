import ChatInterface from "./components/ChatInterface";

export default function App() {
  return (
    <main className="container">
      <header className="hero">
        <div>
          <p className="eyebrow">Conversational AI integration workbench</p>
          <h1>TeleConnect Assistant</h1>
          <p className="intro">
            Exercise authenticated chat, source-grounded retrieval, guardrail events, tool decisions,
            and browser speech input/output against the same orchestration API used by telephony webhooks.
          </p>
        </div>
        <div className="architecture" aria-label="Architecture summary">
          <span>OAuth2</span>
          <span>Hybrid NLU + RAG</span>
          <span>Policy-gated tools</span>
          <span>Signed voice webhooks</span>
        </div>
      </header>
      <ChatInterface />
    </main>
  );
}
