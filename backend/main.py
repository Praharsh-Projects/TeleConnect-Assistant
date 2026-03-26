from fastapi import FastAPI

from .database import Base, engine
from .rag import _build_retriever
from .routes.chat import router as chat_router
from .routes.history import router as history_router
from .routes.voice import router as voice_router

app = FastAPI(title="TeleConnect Assistant", version="1.0.0")


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)
    _build_retriever()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(chat_router)
app.include_router(history_router)
app.include_router(voice_router)
