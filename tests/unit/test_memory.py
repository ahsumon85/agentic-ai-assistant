"""FR-012. Redis-shaped serialization against a fake client."""

from agentic_assistant.memory.store import RedisMemory, RedisTodos
from agentic_assistant.models import Conversation, Message


class FakeRedis:
    def __init__(self):
        self.data = {}

    def get(self, key):
        return self.data.get(key)

    def set(self, key, value):
        self.data[key] = value

    def delete(self, key):
        return 1 if self.data.pop(key, None) is not None else 0


def test_redis_memory_round_trip():
    store = RedisMemory(FakeRedis())
    conversation = Conversation(
        id="abc",
        messages=[Message(role="user", content="hello")],
    )
    store.save(conversation)
    loaded = store.get("abc")
    assert loaded is not None
    assert loaded.messages[0].content == "hello"
    assert store.delete("abc") is True
    assert store.get("abc") is None
    assert store.delete("abc") is False


def test_redis_todos_round_trip():
    store = RedisTodos(FakeRedis())
    item = store.add("abc", "Write specs")
    assert store.list("abc")[0].title == "Write specs"
    assert store.complete("abc", item.id) is not None
    assert store.list("abc")[0].done is True
    assert store.delete("abc", item.id) is True
    assert store.list("abc") == []
    store.add("abc", "gone")
    store.delete_conversation("abc")
    assert store.list("abc") == []
