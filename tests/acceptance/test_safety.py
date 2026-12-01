"""FR-005. The step budget over HTTP."""

from fastapi.testclient import TestClient

from tests.conftest import make_app
from tests.fakes import ScriptedChatModel, tool_call
from tests.sse_util import answer_text, parse_sse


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
