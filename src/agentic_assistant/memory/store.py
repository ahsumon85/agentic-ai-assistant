"""In-process conversation store for the agent loop.

Redis and the fallback switch arrive with the memory pull request. This module
is the interface the chat route already calls.
"""

from __future__ import annotations

import uuid
from typing import Protocol

from agentic_assistant.config import Settings
from agentic_assistant.models import Conversation, Todo


class TodoStore(Protocol):
    def list(self, conversation_id: str) -> list[Todo]: ...

    def add(self, conversation_id: str, title: str) -> Todo: ...

    def complete(self, conversation_id: str, todo_id: str) -> Todo | None: ...

    def delete(self, conversation_id: str, todo_id: str) -> bool: ...

    def delete_conversation(self, conversation_id: str) -> None: ...


class InMemoryMemory:
    kind = "memory"

    def __init__(self) -> None:
        self._items: dict[str, Conversation] = {}

    def get(self, conversation_id: str) -> Conversation | None:
        item = self._items.get(conversation_id)
        return item.model_copy(deep=True) if item else None

    def save(self, conversation: Conversation) -> None:
        self._items[conversation.id] = conversation.model_copy(deep=True)

    def delete(self, conversation_id: str) -> bool:
        return self._items.pop(conversation_id, None) is not None


class InMemoryTodos:
    def __init__(self) -> None:
        self._items: dict[str, list[Todo]] = {}

    def list(self, conversation_id: str) -> list[Todo]:
        return [item.model_copy() for item in self._items.get(conversation_id, [])]

    def add(self, conversation_id: str, title: str) -> Todo:
        item = Todo(id=uuid.uuid4().hex[:8], title=title, done=False)
        self._items.setdefault(conversation_id, []).append(item)
        return item.model_copy()

    def complete(self, conversation_id: str, todo_id: str) -> Todo | None:
        for item in self._items.get(conversation_id, []):
            if item.id == todo_id:
                item.done = True
                return item.model_copy()
        return None

    def delete(self, conversation_id: str, todo_id: str) -> bool:
        items = self._items.get(conversation_id, [])
        for index, item in enumerate(items):
            if item.id == todo_id:
                del items[index]
                return True
        return False

    def delete_conversation(self, conversation_id: str) -> None:
        self._items.pop(conversation_id, None)


def build_memory_and_todos(settings: Settings) -> tuple[InMemoryMemory, InMemoryTodos]:
    del settings
    return InMemoryMemory(), InMemoryTodos()
