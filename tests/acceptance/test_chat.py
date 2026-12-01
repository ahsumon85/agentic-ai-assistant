"""FR-001, FR-006, FR-007, and FR-011. Streamed chat and read-only tools."""

from fastapi.testclient import TestClient

from tests.conftest import make_app, make_client
from tests.fakes import ScriptedChatModel, answer_then_ok, tool_then_answer
from tests.sse_util import answer_text, parse_sse, phases


def test_chat_streams_answer():
    """FR-001. meta, plan, self_check, tokens, done."""
    client = make_client(ScriptedChatModel(responses=answer_then_ok("Hello from the agent.")))
    response = client.post("/chat", json={"message": "Hi"})
    assert response.status_code == 200
    assert "text/event-stream" in response.headers["content-type"]
    events = parse_sse(response.text)
    names = [name for name, _data in events]
    assert names[0] == "meta"
    assert names[-1] == "done"
    assert events[0][1]["conversation_id"] == events[-1][1]["conversation_id"]
    assert "plan" in phases(events)
    assert "self_check" in phases(events)
    assert answer_text(events) == "Hello from the agent."


def test_chat_requires_configured_model(monkeypatch):
    """FR-011. 503 before any stream, and nothing is stored."""
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    app = make_app(None)
    client = TestClient(app)
    response = client.post("/chat", json={"message": "Hi"})
    assert response.status_code == 503
    assert "configured" in response.json()["detail"]
    assert app.state.memory._items == {}


def test_empty_and_oversized_messages_are_rejected():
    client = make_client(ScriptedChatModel(responses=answer_then_ok("unused")))
    assert client.post("/chat", json={"message": ""}).status_code == 422
    assert client.post("/chat", json={"message": "x" * 8001}).status_code == 422


def test_unknown_conversation_is_404():
    """FR-002."""
    client = make_client(ScriptedChatModel(responses=answer_then_ok("nope")))
    response = client.post("/chat", json={"message": "Hi", "conversation_id": "missing"})
    assert response.status_code == 404
    assert response.json()["detail"] == "Conversation not found"


def test_calculator_tool_runs():
    """FR-006. (2+3)*4 → 20."""
    client = make_client(
        ScriptedChatModel(
            responses=tool_then_answer("calculator", {"expression": "(2+3)*4"}, "The result is 20.")
        )
    )
    response = client.post("/chat", json={"message": "What is (2+3)*4?"})
    events = parse_sse(response.text)
    tool_events = [data for name, data in events if name == "tool"]
    assert tool_events[0]["name"] == "calculator"
    assert tool_events[0]["output"] == "20"
    assert answer_text(events) == "The result is 20."


def test_weather_tool_runs_without_network():
    """FR-007."""

    def fake_get(url, params, timeout):
        if "search" in url:
            return {
                "results": [
                    {
                        "name": "Dhaka",
                        "country": "Bangladesh",
                        "latitude": 23.8,
                        "longitude": 90.4,
                    }
                ]
            }
        return {"current": {"temperature_2m": 31.5, "weather_code": 1, "wind_speed_10m": 12}}

    client = make_client(
        ScriptedChatModel(
            responses=tool_then_answer("weather", {"location": "Dhaka"}, "It is warm.")
        ),
        weather_getter=fake_get,
    )
    response = client.post("/chat", json={"message": "Weather in Dhaka?"})
    events = parse_sse(response.text)
    output = next(data["output"] for name, data in events if name == "tool")
    assert "Dhaka" in output
    assert "31.5°C" in output
    assert answer_text(events) == "It is warm."
