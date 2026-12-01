"""Redis-backed stores with an in-process fallback.

The interface is what tests and the API use. `REDIS_URL` selects Redis.
A failed ping falls back to memory so a missing daemon does not take down
a local chat. See FR-012 and specs/001-agentic-chat/research.md.
"""

from __future__ import annotations

import json
import logging
import time
import uuid
from typing import Protocol

from agentic_assistant.config import Settings
from agentic_assistant.models import Conversation, Todo

logger = logging.getLogger(__name__)


class MemoryStore(Protocol):
    kind: str

    def get(self, conversation_id: str) -> Conversation | None: ...

    def save(self, conversation: Conversation) -> None: ...

    def delete(self, conversation_id: str) -> bool: ...


class TodoStore(Protocol):
    def list(self, conversation_id: str) -> list[Todo]: ...

    def add(self, conversation_id: str, title: str) -> Todo: ...

    def complete(self, conversation_id: str, todo_id: str) -> Todo | None: ...

    def delete(self, conversation_id: str, todo_id: str) -> bool: ...

    def delete_conversation(self, conversation_id: str) -> None: ...


def new_todo_id() -> str:
    return uuid.uuid4().hex[:8]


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
        item = Todo(id=new_todo_id(), title=title, done=False)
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


class RedisMemory:
    kind = "redis"

    def __init__(self, client: object, prefix: str = "conv:") -> None:
        self._client = client
        self._prefix = prefix

    def get(self, conversation_id: str) -> Conversation | None:
        raw = self._client.get(self._prefix + conversation_id)  # type: ignore[attr-defined]
        if raw is None:
            return None
        return Conversation.model_validate_json(raw)

    def save(self, conversation: Conversation) -> None:
        self._client.set(self._prefix + conversation.id, conversation.model_dump_json())  # type: ignore[attr-defined]

    def delete(self, conversation_id: str) -> bool:
        return bool(self._client.delete(self._prefix + conversation_id))  # type: ignore[attr-defined]


class RedisTodos:
    def __init__(self, client: object, prefix: str = "todo:") -> None:
        self._client = client
        self._prefix = prefix

    def _load(self, conversation_id: str) -> list[Todo]:
        raw = self._client.get(self._prefix + conversation_id)  # type: ignore[attr-defined]
        if not raw:
            return []
        return [Todo.model_validate(item) for item in json.loads(raw)]

    def _store(self, conversation_id: str, items: list[Todo]) -> None:
        payload = json.dumps([item.model_dump() for item in items])
        self._client.set(self._prefix + conversation_id, payload)  # type: ignore[attr-defined]

    def list(self, conversation_id: str) -> list[Todo]:
        return self._load(conversation_id)

    def add(self, conversation_id: str, title: str) -> Todo:
        items = self._load(conversation_id)
        item = Todo(id=new_todo_id(), title=title, done=False)
        items.append(item)
        self._store(conversation_id, items)
        return item

    def complete(self, conversation_id: str, todo_id: str) -> Todo | None:
        items = self._load(conversation_id)
        for item in items:
            if item.id == todo_id:
                item.done = True
                self._store(conversation_id, items)
                return item
        return None

    def delete(self, conversation_id: str, todo_id: str) -> bool:
        items = self._load(conversation_id)
        kept = [item for item in items if item.id != todo_id]
        if len(kept) == len(items):
            return False
        self._store(conversation_id, kept)
        return True

    def delete_conversation(self, conversation_id: str) -> None:
        self._client.delete(self._prefix + conversation_id)  # type: ignore[attr-defined]


def connect_redis(url: str) -> object | None:
    import redis

    client = redis.Redis.from_url(url, decode_responses=True, socket_connect_timeout=2)
    delay = 0.2
    last_error: Exception | None = None
    for _ in range(5):
        try:
            client.ping()
            return client
        except redis.RedisError as exc:
            last_error = exc
            time.sleep(delay)
            delay *= 2
    logger.warning("Redis unavailable (%s); using in-memory stores", last_error)
    return None


def build_memory_and_todos(settings: Settings) -> tuple[MemoryStore, TodoStore]:
    if settings.redis_url:
        client = connect_redis(settings.redis_url)
        if client is not None:
            return RedisMemory(client), RedisTodos(client)
    return InMemoryMemory(), InMemoryTodos()
