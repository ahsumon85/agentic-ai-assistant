"""Assemble the tool list for one conversation."""

from agentic_assistant.tools.calculator import calculator


def build_tools(*, conversation_id: str, todos=None, weather_getter=None) -> list:
    del conversation_id, todos, weather_getter
    return [calculator]
