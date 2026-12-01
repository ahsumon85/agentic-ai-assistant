"""FR-005 and FR-008. Confirmation gate and the step budget over HTTP."""

from fastapi.testclient import TestClient

from tests.conftest import make_app
from tests.fakes import ScriptedChatModel, tool_call, tool_then_answer
from tests.sse_util import answer_text, parse_sse


def test_mutating_todo_requires_confirmation():
    """FR-008. confirm false does not write."""
    app = make_app(
        ScriptedChatModel(responses=[tool_call("todo", {"action": "add", "title": "Buy milk"})])
    )
    client = TestClient(app)
    response = client.post("/chat", json={"message": "Add buy milk", "confirm": False})
    events = parse_sse(response.text)
    names = [name for name, _data in events]
    assert "confirmation_required" in names
    assert "tool" not in names
    assert "confirm set to true" in answer_text(events)
    conversation_id = events[0][1]["conversation_id"]
    assert app.state.todos.list(conversation_id) == []


def test_confirmed_todo_is_stored():
    """FR-008. confirm true runs add."""
    app = make_app(
        ScriptedChatModel(
            responses=tool_then_answer(
                "todo",
                {"action": "add", "title": "Buy milk"},
                "I added it.",
            )
        )
    )
    client = TestClient(app)
    response = client.post(
        "/chat",
        json={"message": "Add buy milk", "confirm": True},
    )
    events = parse_sse(response.text)
    output = next(data["output"] for name, data in events if name == "tool")
    assert output.startswith("Added ")
    assert "Buy milk" in output
    conversation_id = events[0][1]["conversation_id"]
    assert app.state.todos.list(conversation_id)[0].title == "Buy milk"


def test_list_todos_does_not_need_confirmation():
    """FR-008. list is read-only."""
    from langchain_core.messages import AIMessage

    model = ScriptedChatModel(
        responses=[
            tool_call("todo", {"action": "add", "title": "Write specs"}, "call-1"),
            AIMessage(content="Added."),
            AIMessage(content="OK"),
            tool_call("todo", {"action": "list"}, "call-2"),
            AIMessage(content="Listed."),
            AIMessage(content="OK"),
        ]
    )
    app = make_app(model)
    client = TestClient(app)
    first = parse_sse(client.post("/chat", json={"message": "add it", "confirm": True}).text)
    conversation_id = first[0][1]["conversation_id"]
    second = parse_sse(
        client.post(
            "/chat",
            json={"message": "list them", "conversation_id": conversation_id, "confirm": False},
        ).text
    )
    output = next(data["output"] for name, data in second if name == "tool")
    assert "Write specs" in output
    assert "[open]" in output


def test_step_limit_streams_stop_message():
    """FR-005."""
    client = TestClient(
        make_app(
            ScriptedChatModel(fallback=tool_call("calculator", {"expression": "1+1"}, "loop")),
            agent_max_steps=2,
        )
    )
    events = parse_sse(client.post("/chat", json={"message": "loop"}).text)
    tool_events = [data for name, data in events if name == "tool"]
    assert len(tool_events) == 2
    assert "maximum number of agent steps (2)" in answer_text(events)
