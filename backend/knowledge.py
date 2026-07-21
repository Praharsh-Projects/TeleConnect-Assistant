import re
import sqlite3
from pathlib import Path

from .models import Citation

TOKEN = re.compile(r"[A-Za-z0-9]{2,}")
STOP_WORDS = {
    "about",
    "after",
    "also",
    "and",
    "are",
    "can",
    "for",
    "from",
    "have",
    "help",
    "how",
    "in",
    "is",
    "it",
    "into",
    "my",
    "need",
    "of",
    "or",
    "please",
    "that",
    "the",
    "this",
    "to",
    "what",
    "when",
    "why",
    "with",
    "you",
    "your",
}


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.casefold()).strip("-")


def _chunks(markdown: str, source: str) -> list[tuple[str, str, str, str]]:
    document_title = "Knowledge base"
    current_title: str | None = None
    current_lines: list[str] = []
    chunks: list[tuple[str, str, str, str]] = []

    def flush() -> None:
        if current_title and current_lines:
            body = " ".join(line.strip() for line in current_lines if line.strip())
            if body:
                chunks.append((f"kb-{_slug(current_title)}", current_title, body, source))

    for line in markdown.splitlines():
        if line.startswith("# "):
            document_title = line[2:].strip()
        elif line.startswith("## "):
            flush()
            current_title = line[3:].strip()
            current_lines = []
        else:
            current_lines.append(line)
    flush()
    if not chunks and markdown.strip():
        chunks.append((f"kb-{_slug(document_title)}", document_title, markdown.strip(), source))
    return chunks


class KnowledgeBase:
    def __init__(self, database_path: Path, source_path: Path):
        database_path.parent.mkdir(parents=True, exist_ok=True)
        self.database_path = database_path
        self.source_path = source_path
        self.connection = sqlite3.connect(database_path, check_same_thread=False)
        self.connection.execute(
            """
            CREATE VIRTUAL TABLE IF NOT EXISTS kb_chunks USING fts5(
                evidence_id UNINDEXED,
                title,
                body,
                source UNINDEXED,
                tokenize='porter unicode61'
            )
            """
        )

    def rebuild(self) -> int:
        markdown = self.source_path.read_text(encoding="utf-8")
        parsed = _chunks(markdown, self.source_path.as_posix())
        with self.connection:
            self.connection.execute("DELETE FROM kb_chunks")
            self.connection.executemany(
                "INSERT INTO kb_chunks(evidence_id, title, body, source) VALUES (?, ?, ?, ?)",
                parsed,
            )
        return len(parsed)

    def count(self) -> int:
        row = self.connection.execute("SELECT count(*) FROM kb_chunks").fetchone()
        return int(row[0]) if row else 0

    def search(self, query: str, limit: int = 3) -> list[Citation]:
        terms = [token.casefold() for token in TOKEN.findall(query) if token.casefold() not in STOP_WORDS]
        unique_terms = list(dict.fromkeys(terms))[:12]
        if not unique_terms:
            return []
        expression = " OR ".join(f'"{term}"' for term in unique_terms)
        rows = self.connection.execute(
            """
            SELECT evidence_id, title, body, source, bm25(kb_chunks) AS rank
            FROM kb_chunks
            WHERE kb_chunks MATCH ?
            ORDER BY rank
            LIMIT ?
            """,
            (expression, limit),
        ).fetchall()
        citations: list[Citation] = []
        for evidence_id, title, body, source, rank in rows:
            relevance = min(1.0, max(0.0, 1.0 / (1.0 + abs(float(rank)))))
            citations.append(
                Citation(
                    evidence_id=evidence_id,
                    title=title,
                    source=source,
                    snippet=body[:280],
                    relevance=relevance,
                )
            )
        return citations

    def close(self) -> None:
        self.connection.close()
