"""HTTP routes. Contract: specs/openapi.yaml."""

from __future__ import annotations

import logging
import uuid
from collections.abc import Iterator
from pathlib import Path

from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response, StreamingResponse

from agentic_assistant.agent.graph import build_graph, initial_messages
from agentic_assistant.agent.llm import LLMConfigError, build_chat_model
from agentic_assistant.api.schemas import ChatRequest, DocumentCreated, Error, Health
from agentic_assistant.api.sse import chunk_text, sse
from agentic_assistant.limits import MAX_UPLOAD_BYTES
from agentic_assistant.models import Conversation, Message
from agentic_assistant.tools.registry import build_tools

logger = logging.getLogger(__name__)

_STATIC = Path(__file__).resolve().parent.parent / "static" / "index.html"
_ALLOWED_SUFFIXES = {".txt", ".md"}


class EventStream(StreamingResponse):
    media_type = "text/event-stream"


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

    @app.get("/", include_in_schema=False)
    def index() -> FileResponse:
        return FileResponse(_STATIC)

    @app.post(
        "/chat",
        response_class=EventStream,
        responses={
            200: {
                "description": "SSE stream of the agent run",
                "content": {"text/event-stream": {"schema": {"type": "string"}}},
            },
            404: {"model": Error, "description": "conversation_id does not exist"},
            503: {"model": Error, "description": "LLM provider is not configured"},
        },
    )
    def chat(body: ChatRequest) -> EventStream:
        memory = app.state.memory
        if body.conversation_id:
            conversation = memory.get(body.conversation_id)
            if conversation is None:
                raise HTTPException(status_code=404, detail="Conversation not found")
        else:
            conversation = Conversation(id=str(uuid.uuid4()), messages=[])

        try:
            model = _resolve_model(app)
        except LLMConfigError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc

        settings = app.state.settings
        tools = build_tools(
            conversation_id=conversation.id,
            todos=app.state.todos,
            weather_getter=app.state.weather_getter,
        )
        graph = build_graph(
            model=model,
            tools=tools,
            max_steps=settings.agent_max_steps,
            max_revisions=settings.agent_max_revisions,
            retriever=lambda query: app.state.documents.search(query, settings.rag_top_k),
        )
        messages = initial_messages(conversation.messages, body.message, tools)
        state = {
            "messages": messages,
            "events": [],
            "steps": 0,
            "revisions": 0,
            "confirmed": body.confirm,
            "pending_confirmation": [],
            "final_text": "",
            "stop_reason": "",
        }
        return EventStream(
            _stream(graph, state, memory, conversation, body.message),
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

    @app.get(
        "/conversations/{conversation_id}",
        response_model=Conversation,
        responses={404: {"model": Error}},
    )
    def get_conversation(conversation_id: str) -> Conversation:
        conversation = app.state.memory.get(conversation_id)
        if conversation is None:
            raise HTTPException(status_code=404, detail="Conversation not found")
        return conversation

    @app.delete(
        "/conversations/{conversation_id}",
        status_code=204,
        responses={404: {"model": Error}},
    )
    def delete_conversation(conversation_id: str) -> Response:
        if not app.state.memory.delete(conversation_id):
            raise HTTPException(status_code=404, detail="Conversation not found")
        app.state.todos.delete_conversation(conversation_id)
        return Response(status_code=204)

    @app.post(
        "/documents",
        status_code=201,
        response_model=DocumentCreated,
        responses={400: {"model": Error}},
    )
    def upload_document(file: UploadFile) -> DocumentCreated:
        filename = Path(file.filename or "").name
        suffix = Path(filename).suffix.lower()
        if suffix not in _ALLOWED_SUFFIXES:
            raise HTTPException(status_code=400, detail="Only .txt and .md files are supported")
        data = file.file.read(MAX_UPLOAD_BYTES + 1)
        if not data or not data.strip():
            raise HTTPException(status_code=400, detail="File is empty")
        if len(data) > MAX_UPLOAD_BYTES:
            raise HTTPException(status_code=400, detail="File is larger than 1 MB")
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise HTTPException(status_code=400, detail="File must be UTF-8 text") from exc
        if not text.strip():
            raise HTTPException(status_code=400, detail="File is empty")
        document_id = str(uuid.uuid4())
        chunks = app.state.documents.add_text(document_id, filename, text)
        if chunks < 1:
            raise HTTPException(status_code=400, detail="File is empty")
        return DocumentCreated(document_id=document_id, filename=filename, chunks=chunks)


def _resolve_model(app: FastAPI):
    if app.state.chat_model is not None:
        return app.state.chat_model
    model = build_chat_model(app.state.settings)
    app.state.chat_model = model
    return model


def _stream(graph, state, memory, conversation: Conversation, user_text: str) -> Iterator[str]:
    final_text = ""
    tool_records: list[dict] = []
    try:
        yield sse("meta", {"conversation_id": conversation.id})
        for update in graph.stream(state, stream_mode="updates", config={"recursion_limit": 50}):
            for delta in update.values():
                if not isinstance(delta, dict):
                    continue
                if delta.get("final_text"):
                    final_text = str(delta["final_text"])
                for event in delta.get("events") or []:
                    if event["event"] == "tool":
                        tool_records.append(event["data"])
                    yield sse(event["event"], event["data"])
        if not final_text:
            final_text = "I could not produce an answer."
        for piece in chunk_text(final_text):
            yield sse("token", {"text": piece})
        yield sse("done", {"conversation_id": conversation.id})
    except Exception:
        logger.exception("agent run failed")
        final_text = "The agent failed before it could answer."
        yield sse("error", {"detail": final_text})
    finally:
        _persist(memory, conversation, user_text, final_text, tool_records)


def _persist(
    memory,
    conversation: Conversation,
    user_text: str,
    final_text: str,
    tools: list[dict],
) -> None:
    conversation.messages.append(Message(role="user", content=user_text))
    for record in tools:
        conversation.messages.append(
            Message(
                role="tool",
                name=str(record.get("name") or ""),
                content=f"{record.get('name')} -> {record.get('output')}",
            )
        )
    conversation.messages.append(Message(role="assistant", content=final_text))
    memory.save(conversation)
