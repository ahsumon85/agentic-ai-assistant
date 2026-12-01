"""FR-009 / FR-010. Chroma retrieval of a shared token."""

from agentic_assistant.config import Settings
from agentic_assistant.rag.store import build_document_store, chunk_text


def test_chunk_short_text_is_one_piece():
    assert chunk_text("hello") == ["hello"]
    assert chunk_text("   ") == []


def test_search_finds_uploaded_token():
    store = build_document_store(Settings(_env_file=None, chroma_path=None))
    count = store.add_text("doc-1", "note.md", "The launch code is zephyrquota42 for the drill.")
    assert count == 1
    hits = store.search("What is the launch code?", k=2)
    assert hits
    assert "zephyrquota42" in hits[0]["text"]
    assert hits[0]["filename"] == "note.md"
