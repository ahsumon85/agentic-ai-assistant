"""Server-Sent Events formatting. Event names are fixed in specs/openapi.yaml."""

import json

from agentic_assistant.limits import TOKEN_CHUNK_CHARS

EVENT_NAMES = (
    "meta",
    "status",
    "tool",
    "confirmation_required",
    "token",
    "done",
    "error",
)


def sse(event: str, data: dict) -> str:
    payload = json.dumps(data, separators=(",", ":"), default=str)
    return f"event: {event}\ndata: {payload}\n\n"


def chunk_text(text: str, size: int = TOKEN_CHUNK_CHARS) -> list[str]:
    if text == "":
        return [""]
    return [text[i : i + size] for i in range(0, len(text), size)]
