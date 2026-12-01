"""Shared app factory. Tests never read a real .env or call a provider."""

from fastapi.testclient import TestClient

from agentic_assistant.config import Settings
from agentic_assistant.main import create_app


def make_app(model=None, weather_getter=None, **settings):
    config = Settings(_env_file=None, redis_url=None, chroma_path=None, **settings)
    app = create_app(settings=config, chat_model=model)
    if weather_getter is not None:
        app.state.weather_getter = weather_getter
    return app


def make_client(model=None, weather_getter=None, **settings) -> TestClient:
    return TestClient(make_app(model, weather_getter=weather_getter, **settings))
