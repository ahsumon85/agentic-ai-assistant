"""Chroma document index with a local hashing embedding.

The default Chroma embedding downloads a neural model. A hashing bag-of-words
keeps CI and Codespaces offline after install and is enough to retrieve a
note that shares words with the question. See specs/001-agentic-chat/research.md.
"""

from __future__ import annotations

import hashlib
import os
import re
from pathlib import Path

from agentic_assistant.config import Settings
from agentic_assistant.limits import CHUNK_OVERLAP, CHUNK_SIZE

os.environ.setdefault("ANONYMIZED_TELEMETRY", "False")

_DIM = 256
_TOKEN = re.compile(r"[a-z0-9]+")


def embed_text(text: str) -> list[float]:
    vector = [0.0] * _DIM
    tokens = _TOKEN.findall(text.lower())
    if not tokens:
        return vector
    for token in tokens:
        digest = hashlib.md5(token.encode("utf-8"), usedforsecurity=False).hexdigest()
        index = int(digest, 16) % _DIM
        vector[index] += 1.0
    norm = sum(value * value for value in vector) ** 0.5 or 1.0
    return [value / norm for value in vector]


def chunk_text(text: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    body = text.strip()
    if not body:
        return []
    if len(body) <= size:
        return [body]
    chunks: list[str] = []
    start = 0
    while start < len(body):
        end = min(len(body), start + size)
        chunks.append(body[start:end])
        if end == len(body):
            break
        start = end - overlap
    return chunks


class HashEmbedding:
    """Chroma embedding function. `__call__` must be named `input`."""

    def __call__(self, input: list[str]) -> list[list[float]]:
        return [embed_text(text) for text in input]

    @staticmethod
    def name() -> str:
        return "hash-embedding"

    def embed_documents(self, input: list[str]) -> list[list[float]]:
        return self(input)

    def embed_query(self, input: str | list[str]) -> list[list[float]] | list[float]:
        if isinstance(input, str):
            return embed_text(input)
        return self(input)

    def get_config(self) -> dict:
        return {}

    def is_legacy(self) -> bool:
        return False

    def default_space(self) -> str:
        return "cosine"

    def supported_spaces(self) -> list[str]:
        return ["cosine", "l2", "ip"]

    @staticmethod
    def build_from_config(config: dict) -> HashEmbedding:
        del config
        return HashEmbedding()


def _register_embedding() -> None:
    from chromadb.utils.embedding_functions import register_embedding_function

    register_embedding_function(HashEmbedding)


_register_embedding()


class ChromaDocumentStore:
    kind = "chroma"

    def __init__(self, collection: object) -> None:
        self._collection = collection

    def add_text(self, document_id: str, filename: str, text: str) -> int:
        chunks = chunk_text(text)
        if not chunks:
            return 0
        ids = [f"{document_id}:{index}" for index in range(len(chunks))]
        metadatas = [
            {"document_id": document_id, "filename": filename, "chunk_index": index}
            for index in range(len(chunks))
        ]
        self._collection.add(ids=ids, documents=chunks, metadatas=metadatas)  # type: ignore[attr-defined]
        return len(chunks)

    def search(self, query: str, k: int = 4) -> list[dict]:
        if not query.strip():
            return []
        try:
            count = int(self._collection.count())  # type: ignore[attr-defined]
        except Exception:
            return []
        if count == 0:
            return []
        result = self._collection.query(query_texts=[query], n_results=min(k, count))  # type: ignore[attr-defined]
        documents = (result.get("documents") or [[]])[0] or []
        metadatas = (result.get("metadatas") or [[]])[0] or []
        hits: list[dict] = []
        for text, meta in zip(documents, metadatas, strict=False):
            meta = meta or {}
            hits.append(
                {
                    "text": text,
                    "filename": meta.get("filename", ""),
                    "chunk_index": int(meta.get("chunk_index", 0)),
                    "document_id": meta.get("document_id", ""),
                }
            )
        return hits


def build_document_store(settings: Settings) -> ChromaDocumentStore:
    import chromadb
    from chromadb.config import Settings as ChromaSettings

    chroma_settings = ChromaSettings(anonymized_telemetry=False)
    embedding = HashEmbedding()
    if settings.chroma_path:
        path = Path(settings.chroma_path)
        path.mkdir(parents=True, exist_ok=True)
        client = chromadb.PersistentClient(path=str(path), settings=chroma_settings)
    else:
        client = chromadb.EphemeralClient(settings=chroma_settings)
    collection = client.get_or_create_collection(
        name="documents",
        embedding_function=embedding,
    )
    return ChromaDocumentStore(collection)
