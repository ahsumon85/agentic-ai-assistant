"""Which tool calls must wait for confirm=true. See specs/agent.md."""

MUTATING_TODO_ACTIONS = frozenset({"add", "complete", "delete"})


def requires_confirmation(name: str, args: dict | None) -> bool:
    if name != "todo":
        return False
    action = str((args or {}).get("action", "")).strip().lower()
    return action in MUTATING_TODO_ACTIONS


def confirmation_message(name: str, args: dict | None) -> str:
    args = args or {}
    if name == "todo":
        action = str(args.get("action", "change")).strip().lower() or "change"
        detail = args.get("title") or args.get("todo_id") or ""
        extra = f" {detail}" if detail else ""
        return (
            f"I need your confirmation before I {action} a todo{extra}. "
            "Send the request again with confirm set to true."
        )
    return (
        f"I need your confirmation before I run {name}. "
        "Send the request again with confirm set to true."
    )
