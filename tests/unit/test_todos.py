"""FR-008. specs/tools/todo.md."""

from agentic_assistant.memory.store import InMemoryTodos
from agentic_assistant.tools.todos import run_todo


def test_add_list_complete_delete():
    store = InMemoryTodos()
    assert run_todo(store, "c1", "list") == "No todos."
    added = run_todo(store, "c1", "add", title="Buy milk")
    assert added.startswith("Added ")
    todo_id = added.split()[1].rstrip(":")
    listed = run_todo(store, "c1", "list")
    assert f"{todo_id} [open] Buy milk" in listed
    assert run_todo(store, "c1", "complete", todo_id=todo_id) == f"Completed {todo_id}: Buy milk"
    assert "[done]" in run_todo(store, "c1", "list")
    assert run_todo(store, "c1", "delete", todo_id=todo_id) == f"Deleted {todo_id}"
    assert run_todo(store, "c1", "list") == "No todos."


def test_errors():
    store = InMemoryTodos()
    assert run_todo(store, "c1", "dance") == "Error: unknown action"
    assert run_todo(store, "c1", "add", title="  ") == "Error: title is required"
    assert run_todo(store, "c1", "complete") == "Error: todo_id is required"
    assert run_todo(store, "c1", "delete", todo_id="missing") == "Error: todo not found"
