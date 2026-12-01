"""FR-011. Health reports liveness without a model key."""

from fastapi.testclient import TestClient

from agentic_assistant.config import Settings
from agentic_assistant.main import create_app


def test_health_without_provider_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    app = create_app(settings=Settings(_env_file=None, openai_api_key=None))
    body = TestClient(app).get("/health").json()
    assert body["status"] == "ok"
    assert body["llm_configured"] is False
    assert body["llm_provider"] == "openai"
    assert body["memory"] == "memory"
    assert "rag" in body


def test_health_when_model_is_injected():
    app = create_app(settings=Settings(_env_file=None), chat_model=object())
    body = TestClient(app).get("/health").json()
    assert body["llm_configured"] is True
