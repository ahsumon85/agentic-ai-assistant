"""Request and response models that are not stored domain records."""

from typing import Literal

from pydantic import BaseModel, Field

from agentic_assistant.limits import MAX_MESSAGE_CHARS


class Health(BaseModel):
    status: Literal["ok"]
    memory: str
    rag: str
    llm_provider: Literal["openai", "gemini"]
    llm_configured: bool


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=MAX_MESSAGE_CHARS)
    conversation_id: str | None = None
    confirm: bool = False


class DocumentCreated(BaseModel):
    document_id: str
    filename: str
    chunks: int = Field(ge=1)


class Error(BaseModel):
    detail: str
