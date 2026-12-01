"""FR-005. Step limit and self-check revision cap. specs/agent.md."""

from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.tools import tool

from agentic_assistant.agent.graph import build_graph
from tests.fakes import ScriptedChatModel, tool_call


@tool
def echo(value: str) -> str:
    """Return the given value. Test double for the step cap."""
    return value


def _state(text="help"):
    return {
        "messages": [HumanMessage(content=text)],
        "events": [],
        "steps": 0,
        "revisions": 0,
        "confirmed": False,
        "pending_confirmation": [],
        "final_text": "",
        "stop_reason": "",
    }


def test_revision_cap_keeps_latest_draft():
    model = ScriptedChatModel(
        responses=[
            AIMessage(content="vague"),
            AIMessage(content="REVISE: vague"),
            AIMessage(content="specific"),
            AIMessage(content="REVISE: still"),
        ]
    )
    graph = build_graph(
        model=model,
        tools=[echo],
        max_steps=8,
        max_revisions=1,
        retriever=lambda _query: [],
    )
    result = graph.invoke(_state(), config={"recursion_limit": 50})
    assert result["final_text"] == "specific"


def test_step_limit_stops_tool_loop():
    model = ScriptedChatModel(fallback=tool_call("echo", {"value": "2"}, "loop"))
    graph = build_graph(
        model=model,
        tools=[echo],
        max_steps=2,
        max_revisions=2,
        retriever=lambda _query: [],
    )
    result = graph.invoke(_state("add"), config={"recursion_limit": 50})
    assert result["stop_reason"] == "max_steps"
    assert "maximum number of agent steps (2)" in result["final_text"]
    tool_events = [event for event in result["events"] if event["event"] == "tool"]
    assert len(tool_events) == 2
    assert all(event["data"]["output"] == "2" for event in tool_events)
