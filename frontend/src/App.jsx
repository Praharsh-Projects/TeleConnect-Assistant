import ChatInterface from "./components/ChatInterface";

export default function App() {
  return (
    <main className="container">
      <header>
        <h1>TeleConnect Assistant</h1>
        <p>Telecom support chatbot with intent detection, slot filling, and RAG-backed FAQ answers.</p>
      </header>
      <ChatInterface />
    </main>
  );
}
