"""Parse the SSE frames described in specs/openapi.yaml."""

import json


def parse_sse(raw: str) -> list[tuple[str, dict]]:
    events: list[tuple[str, dict]] = []
    event = "message"
    data_lines: list[str] = []
    for line in raw.splitlines():
        if line.startswith("event:"):
            event = line[len("event:") :].strip()
        elif line.startswith("data:"):
            data_lines.append(line[len("data:") :].strip())
        elif line == "" and data_lines:
            events.append((event, json.loads("\n".join(data_lines))))
            event = "message"
            data_lines = []
    if data_lines:
        events.append((event, json.loads("\n".join(data_lines))))
    return events


def answer_text(events: list[tuple[str, dict]]) -> str:
    return "".join(data["text"] for name, data in events if name == "token")


def phases(events: list[tuple[str, dict]]) -> list[str]:
    return [data["phase"] for name, data in events if name == "status" and "phase" in data]
