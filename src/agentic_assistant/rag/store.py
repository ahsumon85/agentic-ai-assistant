"""Placeholder document index until the Chroma pull request."""

from agentic_assistant.config import Settings


class NullDocumentStore:
    kind = "none"

    def search(self, query: str, k: int = 4) -> list[dict]:
        del query, k
        return []


def build_document_store(settings: Settings) -> NullDocumentStore:
    del settings
    return NullDocumentStore()
