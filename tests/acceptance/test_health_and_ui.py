"""FR-011, FR-014. Health flags and the chat page controls."""

from fastapi.testclient import TestClient

from tests.conftest import make_app, make_client
from tests.fakes import ScriptedChatModel


def test_health_when_model_is_injected():
    client = make_client(ScriptedChatModel())
    body = client.get("/health").json()
    assert body["status"] == "ok"
    assert body["llm_configured"] is True
    assert body["memory"] == "memory"
    assert body["rag"] == "chroma"
    assert body["llm_provider"] == "openai"


def test_health_reports_missing_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    client = TestClient(make_app(None))
    body = client.get("/health").json()
    assert body["status"] == "ok"
    assert body["llm_configured"] is False


def test_chat_page_has_message_confirm_and_upload():
    """FR-014."""
    client = make_client(None)
    page = client.get("/")
    assert page.status_code == 200
    html = page.text
    assert 'id="message"' in html
    assert 'id="confirm"' in html
    assert 'type="file"' in html
    assert "viewport" in html
