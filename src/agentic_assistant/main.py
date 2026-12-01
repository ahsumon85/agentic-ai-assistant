"""FastAPI application factory."""

import os

from fastapi import FastAPI

from agentic_assistant import __version__
from agentic_assistant.api.routes import register_routes
from agentic_assistant.config import Settings, get_settings
from agentic_assistant.memory.store import MemoryStore, TodoStore, build_memory_and_todos
from agentic_assistant.rag.store import ChromaDocumentStore, build_document_store
from agentic_assistant.tools.weather import Getter


def create_app(
    settings: Settings | None = None,
    chat_model=None,
    memory: MemoryStore | None = None,
    todos: TodoStore | None = None,
    documents: ChromaDocumentStore | None = None,
    weather_getter: Getter | None = None,
) -> FastAPI:
    settings = settings or get_settings()
    if memory is None or todos is None:
        built_memory, built_todos = build_memory_and_todos(settings)
        memory = memory or built_memory
        todos = todos or built_todos
    documents = documents or build_document_store(settings)
    app = FastAPI(
        title="Agentic AI Assistant API",
        version=__version__,
        description=(
            "HTTP API for the agentic chat assistant. "
            "POST /chat streams Server-Sent Events: "
            "meta, status, tool, confirmation_required, token, done, error."
        ),
    )
    app.state.settings = settings
    app.state.chat_model = chat_model
    app.state.memory = memory
    app.state.todos = todos
    app.state.documents = documents
    app.state.weather_getter = weather_getter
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
