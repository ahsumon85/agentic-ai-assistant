"""Assemble the tool list for one conversation."""

from agentic_assistant.tools.calculator import calculator
from agentic_assistant.tools.todos import build_todo_tool
from agentic_assistant.tools.weather import build_weather_tool


def build_tools(*, conversation_id: str, todos=None, weather_getter=None) -> list:
    return [
        calculator,
        build_weather_tool(weather_getter),
        build_todo_tool(todos, conversation_id),
    ]
