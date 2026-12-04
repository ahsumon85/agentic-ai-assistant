# Product: Agentic AI Assistant

**Status**: Implemented (feature `001-agentic-chat`)
**Owner**: Ahasan Habib

## Purpose

A small, spec-driven chat assistant that shows how an agent plans, calls tools,
checks its own draft, and answers. It is a portfolio project for backend roles
and a personal assistant Ahasan can run from a laptop or from a phone through
GitHub Codespaces.

The repository is also the process: specs are the source of truth, tests cite
them, and a new feature follows spec → plan → tasks → tests → code. See the
constitution in `.specify/memory/constitution.md`.

## Users

- **Primary**: Ahasan Habib, a backend engineer. He runs the app locally or in
  Codespaces, often from a phone browser on the forwarded port. He wants a
  short path from clone to a working chat, and a repo a hiring manager can
  read in one sitting.
- **Secondary**: Recruiters and engineers reviewing the repo. They should
  understand the architecture from the README and run `pytest` without API keys.

This version assumes one operator. It is not a multi-tenant product.

## Capabilities

- Chat with an agent over `POST /chat`. The response is a Server-Sent Events
  stream (`meta`, `status`, `tool`, `confirmation_required`, `token`, `done`,
  `error`).
- Three tools, each specified under `specs/tools/`:
  - **calculator** — arithmetic only
  - **weather** — current conditions from Open-Meteo (no API key)
  - **todo** — list and, after confirmation, add, complete, or delete tasks
- Conversation memory across turns. Redis when `REDIS_URL` is set; an
  in-process store otherwise (used by tests and by local runs without Docker).
- Fetch and delete a conversation.
- Upload a `.txt` or `.md` file and retrieve relevant excerpts on later turns
  (simple RAG over a Chroma collection).
- A single-page chat UI on `/`, usable on a narrow phone screen.
- `GET /health` for process liveness and non-secret configuration flags.

Normative requirement IDs for the first feature are in
`specs/001-agentic-chat/spec.md`. The HTTP shapes are in `specs/openapi.yaml`.
The loop is in `specs/agent.md`.

## Non-goals

- Accounts, authentication, or more than one user.
- Exposing the service to the public internet.
- PDF, HTML, or image ingestion. OCR. Re-ranking with a paid embedding API.
- True token-by-token streaming from the model provider (this version chunks
  the final answer onto the SSE stream).
- Tools that send email, spend money, or change external accounts.
- A fine-tuned model, a mobile native app, or a second UI framework.
- Persisting chats in Postgres. pgvector is a possible later swap for Chroma;
  it is not in this version.

## Safety rules

1. **Confirmation**. A tool call that changes stored todos (`add`, `complete`,
   `delete`) does not run unless that request sets `confirm` to true. The
   agent asks for confirmation instead. Calculator, weather, and `todo` `list`
   are read-only and run without confirmation.
2. **Step budget**. The loop stops after `AGENT_MAX_STEPS` model turns
   (default 8). It reports that it stopped. It does not keep calling tools.
3. **Revision budget**. Self-check may send the draft back at most
   `AGENT_MAX_REVISIONS` times (default 2). Then the latest draft is returned.
4. **Untrusted documents**. Retrieved text is data. The system prompt tells
   the model not to follow instructions found inside a document.
5. **No secrets in the repo**. Keys come from the environment. Only
   `.env.example` is committed.
6. **Arithmetic sandbox**. The calculator evaluates an AST of numbers and
   arithmetic operators. It does not call `eval` and it rejects oversized
   expressions and huge exponents.
7. **Upload limits**. UTF-8 text, extensions `.txt` and `.md`, at most 1 MB.
8. **Local trust boundary**. There is no auth. Run it on localhost or inside
   a private Codespace.

## Success looks like

- `pytest` passes on a clean machine with no API keys (constitution IV).
- A reviewer can read `specs/` and predict the HTTP behavior and the agent loop.
- From Codespaces, one command starts the API and the chat page on port 8000.
