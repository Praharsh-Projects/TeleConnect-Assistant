import hashlib
import os
import re
from functools import lru_cache

import numpy as np
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings


class HashEmbeddings(Embeddings):
    """
    Deterministic local embeddings to keep the demo self-contained.
    This avoids external model downloads while still using FAISS retrieval.
    """

    def __init__(self, dimensions: int = 384):
        self.dimensions = dimensions

    def _token_vector(self, token: str) -> np.ndarray:
        token_hash = hashlib.sha256(token.encode("utf-8")).digest()
        seed = int.from_bytes(token_hash[:8], "big", signed=False)
        rng = np.random.default_rng(seed)
        return rng.normal(size=self.dimensions).astype(np.float32)

    def _embed(self, text: str) -> list[float]:
        tokens = re.findall(r"[a-zA-Z0-9]+", text.lower())
        if not tokens:
            return np.zeros(self.dimensions, dtype=np.float32).tolist()

        matrix = np.vstack([self._token_vector(token) for token in tokens])
        vector = matrix.mean(axis=0)
        norm = np.linalg.norm(vector)
        if norm > 0:
            vector = vector / norm
        return vector.astype(np.float32).tolist()

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._embed(text) for text in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._embed(text)


@lru_cache(maxsize=1)
def _build_retriever():
    kb_path = os.getenv("KNOWLEDGE_BASE_PATH", "./knowledge_base/telecom_faq.md")
    if not os.path.exists(kb_path):
        return None

    with open(kb_path, "r", encoding="utf-8") as file:
        content = file.read()

    chunks = [chunk.strip() for chunk in re.split(r"\n##\s+", content) if chunk.strip()]
    documents = [Document(page_content=chunk) for chunk in chunks]

    if not documents:
        return None

    vector_store = FAISS.from_documents(documents, HashEmbeddings())
    return vector_store.as_retriever(search_kwargs={"k": 3})


def retrieve_context(query: str) -> list[str]:
    retriever = _build_retriever()
    if retriever is None:
        return []

    docs = retriever.invoke(query)
    return [doc.page_content for doc in docs]
