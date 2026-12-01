"""HTTP routes. Contract: specs/openapi.yaml."""

from fastapi import FastAPI

from agentic_assistant.api.schemas import Health


def register_routes(app: FastAPI) -> None:
    @app.get("/health", response_model=Health)
    def health() -> Health:
        settings = app.state.settings
        configured = app.state.chat_model is not None or settings.llm_key_configured()
        return Health(
            status="ok",
            memory=app.state.memory.kind,
            rag=app.state.documents.kind,
            llm_provider=settings.llm_provider,
            llm_configured=configured,
        )
