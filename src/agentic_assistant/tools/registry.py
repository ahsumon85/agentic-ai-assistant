"""Assemble the tool list for one conversation."""

from agentic_assistant.tools.calculator import calculator
from agentic_assistant.tools.weather import build_weather_tool


def build_tools(*, conversation_id: str, todos=None, weather_getter=None) -> list:
    del conversation_id, todos
    return [calculator, build_weather_tool(weather_getter)]
