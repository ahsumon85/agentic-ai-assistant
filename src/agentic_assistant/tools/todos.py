"""Conversation todo list. Spec: specs/tools/todo.md. FR-008."""

from __future__ import annotations

from langchain_core.tools import tool

from agentic_assistant.limits import TODO_TITLE_MAX
from agentic_assistant.memory.store import TodoStore


def run_todo(
    store: TodoStore,
    conversation_id: str,
    action: str,
    title: str = "",
    todo_id: str = "",
) -> str:
    action = (action or "").strip().lower()
    title = (title or "").strip()
    todo_id = (todo_id or "").strip()
    if action == "list":
        items = store.list(conversation_id)
        if not items:
            return "No todos."
        lines = []
        for item in items:
            state = "done" if item.done else "open"
            lines.append(f"{item.id} [{state}] {item.title}")
        return "\n".join(lines)
    if action == "add":
        if not title or len(title) > TODO_TITLE_MAX:
            return "Error: title is required"
        item = store.add(conversation_id, title)
        return f"Added {item.id}: {item.title}"
    if action == "complete":
        if not todo_id:
            return "Error: todo_id is required"
        item = store.complete(conversation_id, todo_id)
        if item is None:
            return "Error: todo not found"
        return f"Completed {item.id}: {item.title}"
    if action == "delete":
        if not todo_id:
            return "Error: todo_id is required"
        if not store.delete(conversation_id, todo_id):
            return "Error: todo not found"
        return f"Deleted {todo_id}"
    return "Error: unknown action"


def build_todo_tool(store: TodoStore, conversation_id: str):
    @tool
    def todo(action: str, title: str = "", todo_id: str = "") -> str:
        """Manage this conversation's todos. action is add, list, complete, or delete."""
        return run_todo(store, conversation_id, action, title, todo_id)

    return todo
