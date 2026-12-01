"""Request and response models that are not stored domain records."""

from typing import Literal

from pydantic import BaseModel


class Health(BaseModel):
    status: Literal["ok"]
    memory: str
    rag: str
    llm_provider: Literal["openai", "gemini"]
    llm_configured: bool


class Error(BaseModel):
    detail: str
