"""FastAPI application factory."""

import os

from fastapi import FastAPI

from agentic_assistant import __version__
from agentic_assistant.api.routes import register_routes
from agentic_assistant.config import Settings, get_settings


class _Backend:
    def __init__(self, kind: str) -> None:
        self.kind = kind


def create_app(settings: Settings | None = None, chat_model=None) -> FastAPI:
    settings = settings or get_settings()
    app = FastAPI(
        title="Agentic AI Assistant API",
        version=__version__,
        description="HTTP API for the agentic chat assistant.",
    )
    app.state.settings = settings
    app.state.chat_model = chat_model
    app.state.memory = _Backend("memory")
    app.state.documents = _Backend("none")
    register_routes(app)
    return app


app = create_app()


def main() -> None:
    import uvicorn

    uvicorn.run(
        "agentic_assistant.main:app",
        host=os.environ.get("HOST", "0.0.0.0"),
        port=int(os.environ.get("PORT", "8000")),
    )
