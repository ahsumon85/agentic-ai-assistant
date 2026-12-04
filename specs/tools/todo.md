# Tool: todo

**Name**: `todo`
**Code**: `src/agentic_assistant/tools/todos.py`
**Storage**: the conversation's todo list (Redis or the in-memory fallback)

## Purpose

Track short tasks for the current conversation.

## When to use

The user wants to add, list, complete, or delete a personal task.

## When not to use

Reminders that need a clock, shared team boards, or anything outside this
conversation. Todos are deleted with the conversation.

## Confirmation

| action | Confirmation |
| --- | --- |
| list | Not required |
| add | Required (`confirm: true` on this chat turn) |
| complete | Required |
| delete | Required |

If confirmation is missing, the agent loop does not call this tool. See
`specs/agent.md`.

## Inputs

| Field | Type | Required | Rules |
| --- | --- | --- | --- |
| action | string | yes | `add`, `list`, `complete`, or `delete` |
| title | string | for `add` | Trimmed, 1–200 characters |
| todo_id | string | for `complete` and `delete` | Id returned by `add` or `list` |

## Outputs

| action | Output |
| --- | --- |
| add | `Added {id}: {title}` |
| list, empty | `No todos.` |
| list, items | One todo per line: `{id} [open\|done] {title}` |
| complete | `Completed {id}: {title}` |
| delete | `Deleted {id}` |

## Errors

| Condition | Output |
| --- | --- |
| Unknown action | `Error: unknown action` |
| add without a title | `Error: title is required` |
| complete or delete without todo_id | `Error: todo_id is required` |
| id not on this conversation | `Error: todo not found` |

## Side effects

`add`, `complete`, and `delete` change the todo list for `conversation_id`.
`list` does not. Deleting the conversation deletes its todos.

## Examples

- list on an empty conversation → `No todos.`
- add `Buy milk` → `Added ab12cd34: Buy milk` and a later list shows it open.
- complete that id → the list shows it done.
- delete that id → a later list no longer includes it.
