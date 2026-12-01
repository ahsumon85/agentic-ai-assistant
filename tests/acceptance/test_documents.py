"""FR-009, FR-010. Upload text and retrieve it on a later turn."""

from langchain_core.messages import AIMessage

from agentic_assistant.agent.graph import content_text
from tests.conftest import make_client
from tests.fakes import ScriptedChatModel
from tests.sse_util import answer_text, parse_sse


def test_upload_and_retrieve_unique_token():
    def echo(messages):
        blob = "\n".join(content_text(message) for message in messages)
        if "zephyrquota42" in blob:
            return AIMessage(content="The code is zephyrquota42.")
        return AIMessage(content="missing")

    client = make_client(ScriptedChatModel(responses=[echo, AIMessage(content="OK")]))
    uploaded = client.post(
        "/documents",
        files={
            "file": (
                "note.md",
                b"The launch code is zephyrquota42 for the drill.",
                "text/markdown",
            )
        },
    )
    assert uploaded.status_code == 201
    body = uploaded.json()
    assert body["filename"] == "note.md"
    assert body["chunks"] >= 1
    assert body["document_id"]

    response = client.post("/chat", json={"message": "What is the launch code?"})
    assert answer_text(parse_sse(response.text)) == "The code is zephyrquota42."


def test_rejects_wrong_type_and_large_files():
    client = make_client(None)
    rejected = client.post(
        "/documents",
        files={"file": ("notes.pdf", b"%PDF-1.4", "application/pdf")},
    )
    assert rejected.status_code == 400
    huge = client.post(
        "/documents",
        files={"file": ("big.md", b"a" * 1_000_001, "text/markdown")},
    )
    assert huge.status_code == 400
    empty = client.post(
        "/documents",
        files={"file": ("empty.md", b"   ", "text/markdown")},
    )
    assert empty.status_code == 400
