"""SC-002. The FastAPI schema covers specs/openapi.yaml where practical."""

from pathlib import Path

import yaml

from agentic_assistant import __version__
from tests.conftest import make_app

SPEC_PATH = Path(__file__).resolve().parents[2] / "specs" / "openapi.yaml"
EVENT_NAMES = (
    "meta",
    "status",
    "tool",
    "confirmation_required",
    "token",
    "done",
    "error",
)


def _load():
    return yaml.safe_load(SPEC_PATH.read_text(encoding="utf-8"))


def test_app_covers_spec_paths_methods_and_status_codes():
    spec = _load()
    app_spec = make_app(None).openapi()
    assert app_spec["info"]["title"] == spec["info"]["title"]
    assert app_spec["info"]["version"] == spec["info"]["version"] == __version__

    for path, operations in spec["paths"].items():
        assert path in app_spec["paths"], path
        for method, operation in operations.items():
            assert method in app_spec["paths"][path], (path, method)
            app_responses = app_spec["paths"][path][method]["responses"]
            for code in operation.get("responses", {}):
                assert str(code) in app_responses, (path, method, code)

    chat = app_spec["paths"]["/chat"]["post"]["responses"]["200"]["content"]
    assert "text/event-stream" in chat

    documents = app_spec["paths"]["/documents"]["post"]["requestBody"]["content"]
    assert "multipart/form-data" in documents


def test_schema_properties_and_sse_event_names():
    spec = _load()
    app_schemas = make_app(None).openapi()["components"]["schemas"]
    for name, schema in spec["components"]["schemas"].items():
        assert name in app_schemas, name
        for prop in schema.get("properties", {}):
            assert prop in app_schemas[name]["properties"], (name, prop)
        for required in schema.get("required", []):
            assert required in app_schemas[name].get("required", []), (name, required)

    description = spec["paths"]["/chat"]["post"]["description"]
    for event in EVENT_NAMES:
        assert event in description
