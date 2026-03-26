# TeleConnect Assistant

TeleConnect Assistant is a domain-adaptable telecom chatbot and voice-ready assistant built with FastAPI, LangChain-compatible retrieval, and a React chat UI. It demonstrates intent detection, slot filling, RAG over telecom FAQs, conversation history logging, and Docker-based deployment.

## Architecture

```mermaid
flowchart TD
  A[User Text or Voice Input] --> B[FastAPI Backend]
  B --> C[Intent Detection]
  B --> D[Slot Extraction]
  B --> E[RAG Retriever over Telecom FAQ]
  C --> F[Response Generation]
  D --> F
  E --> F
  F --> G[Chat or Voice Response]
  B --> H[(SQLite or PostgreSQL)]
```

## Features

- Intent detection for billing inquiry, data plan query, coverage check, technical support
- Slot filling for account ID, plan type, and query type
- RAG retrieval with FAISS over `knowledge_base/telecom_faq.md`
- REST endpoints: `/chat`, `/voice`, `/history/{session_id}`, `/health`
- Conversation history persistence
- React chat interface
- Docker Compose local deployment

## Quick Start

```bash
cp .env.example .env
docker compose up --build
# Backend:  http://localhost:8000
# Frontend: http://localhost:5173
```

## API Reference

### POST `/chat`
Request:

```json
{
  "session_id": "demo-1",
  "message": "My bill has extra charges, account 12345678"
}
```

Response fields include intent, slots, RAG context snippets, and assistant response.

### GET `/history/{session_id}`
Returns chronological chat history for the session.

### POST `/voice`
Text-based voice stub endpoint. Send transcript text and receive the same structured response as `/chat`.

## Testing

```bash
pip install -r requirements.txt
pytest
```

- Unit tests: 24 intent utterances
- API tests: `/chat`, `/history`, `/voice`

## Knowledge Base Customization

1. Update `knowledge_base/telecom_faq.md`.
2. Restart backend service.
3. RAG index rebuilds automatically on startup.

## Deployment Notes

- Local: Docker Compose
- Cloud demo: Render/Railway (set `USE_OPENAI=true` and `OPENAI_API_KEY` if you want LLM responses)

## Example Resume Bullets

- Built a domain-adaptable conversational AI assistant using FastAPI, FAISS-based RAG, and structured slot extraction for telecom service queries.
- Designed an end-to-end VoiceBot/ChatBot backend pipeline with intent classification, response generation, and conversation history logging.
- Dockerized and productionized a telecom support assistant with test coverage for intent and API behavior.

## Interview Talking Points

- Why retrieval-augmented responses reduce hallucination risk in domain support bots
- Trade-offs between deterministic intent routing and generative response systems
- Data model and storage scaling strategy for conversation history at telecom scale
