"""Domain records stored for a conversation. Shapes match specs/openapi.yaml."""

from typing import Literal

from pydantic import BaseModel


class Message(BaseModel):
    role: Literal["user", "assistant", "tool"]
    content: str
    name: str | None = None


class Conversation(BaseModel):
    id: str
    messages: list[Message]


class Todo(BaseModel):
    id: str
    title: str
    done: bool = False
