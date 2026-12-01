"""FR-013. Provider selection does not call the network."""

import pytest

from agentic_assistant.agent.llm import LLMConfigError, build_chat_model
from agentic_assistant.config import Settings


def test_missing_openai_key():
    settings = Settings(_env_file=None, llm_provider="openai", openai_api_key=None)
    with pytest.raises(LLMConfigError):
        build_chat_model(settings)


def test_missing_gemini_key():
    settings = Settings(_env_file=None, llm_provider="gemini", google_api_key=None)
    with pytest.raises(LLMConfigError):
        build_chat_model(settings)


def test_builds_openai_model():
    settings = Settings(
        _env_file=None,
        llm_provider="openai",
        openai_api_key="sk-test",
        openai_model="gpt-4o-mini",
    )
    model = build_chat_model(settings)
    assert model.__class__.__name__ == "ChatOpenAI"


def test_builds_gemini_model():
    settings = Settings(
        _env_file=None,
        llm_provider="gemini",
        google_api_key="test-key",
        gemini_model="gemini-2.0-flash",
    )
    model = build_chat_model(settings)
    assert model.__class__.__name__ == "ChatGoogleGenerativeAI"
