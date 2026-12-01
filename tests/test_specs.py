"""The spec tree is present and the OpenAPI document parses. Issues #2–#4 and #9–#11."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]

REQUIRED = (
    ".specify/memory/constitution.md",
    "specs/product.md",
    "specs/openapi.yaml",
    "specs/agent.md",
    "specs/tools/calculator.md",
    "specs/tools/weather.md",
    "specs/tools/todo.md",
    "specs/001-agentic-chat/spec.md",
    "specs/001-agentic-chat/plan.md",
    "specs/001-agentic-chat/tasks.md",
)


def test_required_spec_files_exist():
    missing = [path for path in REQUIRED if not (ROOT / path).is_file()]
    assert missing == []


def test_openapi_document_parses():
    document = yaml.safe_load((ROOT / "specs/openapi.yaml").read_text(encoding="utf-8"))
    assert document["info"]["title"] == "Agentic AI Assistant API"
    assert document["info"]["version"] == "0.1.0"
    for path in ("/health", "/chat", "/conversations/{conversation_id}", "/documents"):
        assert path in document["paths"]
