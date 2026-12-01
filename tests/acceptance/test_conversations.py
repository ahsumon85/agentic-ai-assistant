"""FR-002, FR-003, FR-004. Memory, fetch, and delete."""

from langchain_core.messages import AIMessage

from agentic_assistant.agent.graph import content_text
from tests.conftest import make_client
from tests.fakes import ScriptedChatModel, answer_then_ok
from tests.sse_util import answer_text, parse_sse


def test_second_turn_sees_previous_reply_and_get_returns_it():
    """FR-003."""
    token = "ALPHA-TOKEN"
    model = ScriptedChatModel(
        responses=[
            *answer_then_ok(f"Noted {token}"),
            lambda messages: AIMessage(
                content=(
                    "recall yes"
                    if token in "\n".join(content_text(message) for message in messages)
                    else "recall no"
                )
            ),
            AIMessage(content="OK"),
        ]
    )
    client = make_client(model)
    first = parse_sse(client.post("/chat", json={"message": "Remember this"}).text)
    conversation_id = first[0][1]["conversation_id"]
    second = client.post(
        "/chat",
        json={"message": "What did I ask you to remember?", "conversation_id": conversation_id},
    )
    assert answer_text(parse_sse(second.text)) == "recall yes"

    fetched = client.get(f"/conversations/{conversation_id}")
    assert fetched.status_code == 200
    roles = [message["role"] for message in fetched.json()["messages"]]
    assert roles[0] == "user"
    assert "assistant" in roles
    contents = [message["content"] for message in fetched.json()["messages"]]
    assert f"Noted {token}" in contents


def test_delete_conversation_and_unknown_ids():
    """FR-002, FR-004."""
    client = make_client(ScriptedChatModel(responses=answer_then_ok("stored")))
    created = parse_sse(client.post("/chat", json={"message": "hello"}).text)
    conversation_id = created[0][1]["conversation_id"]
    assert client.delete(f"/conversations/{conversation_id}").status_code == 204
    assert client.get(f"/conversations/{conversation_id}").status_code == 404
    assert client.delete(f"/conversations/{conversation_id}").status_code == 404
    missing = client.get("/conversations/missing")
    assert missing.status_code == 404
    assert missing.json()["detail"] == "Conversation not found"
