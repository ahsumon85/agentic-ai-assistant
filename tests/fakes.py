"""Scripted LangChain chat model for keyless tests."""

import uuid

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from pydantic import ConfigDict


class ScriptedChatModel(BaseChatModel):
    """Return queued AI messages. Callables receive the message list."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    def __init__(self, responses: list | None = None, fallback: AIMessage | None = None, **kwargs):
        super().__init__(**kwargs)
        object.__setattr__(self, "_responses", list(responses or []))
        object.__setattr__(self, "_fallback", fallback or AIMessage(content="OK"))
        object.__setattr__(self, "_i", 0)

    @property
    def _llm_type(self) -> str:
        return "scripted"

    def bind_tools(self, tools, **kwargs):
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs) -> ChatResult:
        if self._i < len(self._responses):
            item = self._responses[self._i]
            object.__setattr__(self, "_i", self._i + 1)
        else:
            item = self._fallback
        if callable(item):
            item = item(messages)
        if isinstance(item, AIMessage):
            # A shared instance keeps one id, and LangGraph then overwrites
            # the earlier turn instead of appending.
            item = item.model_copy(deep=True)
            item.id = str(uuid.uuid4())
        return ChatResult(generations=[ChatGeneration(message=item)])


def tool_call(name: str, args: dict, call_id: str = "call-1") -> AIMessage:
    return AIMessage(
        content="",
        tool_calls=[{"name": name, "args": args, "id": call_id, "type": "tool_call"}],
    )


def answer_then_ok(text: str) -> list[AIMessage]:
    return [AIMessage(content=text), AIMessage(content="OK")]


def tool_then_answer(
    name: str, args: dict, answer: str, call_id: str = "call-1"
) -> list[AIMessage]:
    return [tool_call(name, args, call_id), AIMessage(content=answer), AIMessage(content="OK")]
