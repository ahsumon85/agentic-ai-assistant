# Agent loop

**Implementation**: `src/agentic_assistant/agent/graph.py`
**Model adapter**: `src/agentic_assistant/agent/llm.py`
**Prompts**: `src/agentic_assistant/agent/prompts.py`

The assistant is a LangGraph `StateGraph`. Each chat turn compiles a graph
with the conversation's tools and runs it once. The model is a LangChain
`BaseChatModel`. `LLM_PROVIDER=openai` builds `ChatOpenAI`.
`LLM_PROVIDER=gemini` builds `ChatGoogleGenerativeAI`. Tests pass a scripted
`BaseChatModel` and never call a provider.

## Loop

```text
retrieve → plan → (tools → plan)* → self_check → (plan → …)* → respond
```

1. **retrieve**. Search the document index with the latest user message.
   If there are hits, append them as a system message labeled untrusted data.
   If the index is empty or nothing scores, continue without context.
2. **plan**. Call the model with tools bound. This counts as one agent step.
   - If the reply contains tool calls, go to **tools**.
   - If the reply is text, that text is the draft. Go to **self_check**.
   - If `steps` is already `AGENT_MAX_STEPS`, do not call the model. Set the
     final text to the step-limit message and go to **respond**. Self-check
     is skipped: the stop message is fixed, not a model draft.
3. **tools**. For each planned call:
   - If any call needs confirmation and `confirm` is false, execute nothing.
     Emit `confirmation_required` and go to **respond** with a question.
     Self-check is skipped because no side effect ran and the question is
     fixed copy, not a claim that the action succeeded.
   - Otherwise invoke the tool. A tool exception becomes `Error: …` tool
     output. The loop returns to **plan** so the model can use the output.
4. **self_check**. Call the model with no tools. The user-facing draft is the
   latest assistant text that is not a tool call. The checker replies with
   `OK` or `REVISE: <reason>`.
   - `OK`: keep the draft and go to **respond**.
   - `REVISE` while revisions are under `AGENT_MAX_REVISIONS`: append the
     reason and go back to **plan**.
   - `REVISE` at the revision cap: keep the latest draft and **respond**.
5. **respond**. The route chunks `final_text` into `token` events and then
   emits `done`. The conversation store records the user message, one `tool`
   summary per executed tool, and the assistant final text. Internal
   self-check messages are not stored. On the next turn the model sees user
   and assistant messages only (tool summaries stay in `GET` for the UI).

## Confirmation

`requires_confirmation` is true only for the `todo` tool when `action` is
`add`, `complete`, or `delete`. Confirmation is per request. `confirm: true`
authorizes mutating calls on that turn. It does not replay a previous turn.
Read-only calls in a batch that also contains a mutating call are held too:
the turn asks for confirmation and runs nothing.

## Limits

| Limit | Setting | Default | What counts |
| --- | --- | --- | --- |
| Agent steps | `AGENT_MAX_STEPS` | 8 | Each **plan** model call |
| Self-check revisions | `AGENT_MAX_REVISIONS` | 2 | Each `REVISE` that sends the draft back |
| History replayed | — | 30 messages | User and assistant messages sent back to the model |
| User message | — | 8000 characters | Rejected by request validation (HTTP 422) |

Step-limit copy:

> I stopped because I reached the maximum number of agent steps ({n}). Please narrow the request.

## Errors

| Failure | Behavior |
| --- | --- |
| Provider key missing | HTTP 503 `{"detail": ...}` before any SSE. Nothing is stored. |
| Unknown `conversation_id` | HTTP 404 before any SSE. |
| Tool raises or returns an error string | Tool output is `Error: …`. The plan step may try again inside the step budget. The final answer must not pretend the tool succeeded. |
| Model raises after the stream starts | SSE `error` event with `detail`. The user message and a short assistant error are stored. |
| Self-check reply is neither `OK` nor `REVISE` | Treated as `OK` so a chatty checker cannot trap the loop. |
| Weather or other upstream timeout | Tool error string. No stack trace in the SSE payload. |
| Empty document, bad type, over 1 MB, invalid UTF-8 | HTTP 400 on `POST /documents`. The agent is not involved. |

## SSE events

Defined in `specs/openapi.yaml`. The graph records `status`, `tool`, and
`confirmation_required`. The HTTP layer adds `meta` (first), `token` (chunks
of at most 80 characters), `done`, and `error`.

`status.phase` is one of `retrieve`, `plan`, `tools`, `self_check`.

## State

| Field | Meaning |
| --- | --- |
| messages | LangChain messages. System prompt, history, user turn, tool results. |
| steps | Plan calls so far. |
| revisions | Times self-check sent the draft back. |
| confirmed | The request `confirm` flag. |
| pending_confirmation | Mutating calls held this turn. |
| final_text | Text to stream to the user. |
| stop_reason | `max_steps`, `confirmation_required`, or empty. |

## Traceability

Acceptance coverage:

- Plan, tool, self-check, tokens: `tests/acceptance/test_chat.py`
- Step limit and confirmation interrupt: `tests/acceptance/test_safety.py`
- Revision cap: `tests/unit/test_agent_loop.py`
