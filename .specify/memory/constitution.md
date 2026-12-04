# Agentic AI Assistant Constitution

## Core Principles

### I. Spec before code

Every user-facing behavior is written down before it is implemented. Product
scope lives in `specs/product.md`. The HTTP contract lives in `specs/openapi.yaml`.
Agent behavior lives in `specs/agent.md`. Each tool has its own file under
`specs/tools/`. A feature additionally follows Spec Kit layout:
`specs/<feature>/spec.md`, `plan.md`, and `tasks.md`.

If the code and a spec disagree, the spec is the source of truth until a pull
request changes both.

### II. Traceable requirements

Functional requirements use stable IDs (`FR-001`, …). Acceptance tests name the
requirement they prove in the test docstring. A change that alters behavior
updates the spec, the test, and the code in the same pull request.

### III. Safety before autonomy

The agent may plan and call tools, but it does not take a mutating action
unless the user confirms that turn (`confirm: true` on `POST /chat`). Read-only
tools (calculator, weather, listing todos) may run immediately. The agent loop
stops at `AGENT_MAX_STEPS` (default 8) and at `AGENT_MAX_REVISIONS` (default 2).
Uploaded document text is untrusted data, not instructions.

### IV. Tests run without secrets

Continuous integration and `pytest` must pass with no API keys and no Redis.
The LLM is behind the LangChain chat-model interface and is replaced by a
scripted model in tests. Conversation memory falls back to an in-process store
when `REDIS_URL` is unset. Tests do not call Open-Meteo; they inject a fake
HTTP getter.

### V. One small service, easy from a phone

The default developer loop is a single Python 3.12 process on port 8000, opened
from GitHub Codespaces. The chat UI is a static page served by the API so there
is no second dev server. Dependencies stay in `pyproject.toml`. Secrets stay in
the environment, with `.env.example` as the only committed env file.

### VI. Provider independence

Model calls go through LangChain's chat-model abstraction. `LLM_PROVIDER`
selects OpenAI or Google Gemini. Tool code does not import a provider SDK.
Swapping models must not require a change to the graph, the stores, or the API.

## Engineering constraints

- Language: Python 3.12. Web framework: FastAPI. Agent runtime: LangGraph.
- Lint with Ruff. Format with Ruff. CI runs both the linter and `pytest`.
- No credentials, tokens, or real `.env` files in git.
- Calculator evaluation is an arithmetic AST walk. `eval` is not allowed.
- Supported uploads in this version: UTF-8 `.txt` and `.md`, at most 1 MB.
- This version is a single-user local assistant. It has no authentication.
  Do not expose it on the public internet as-is.

## Quality gates

A feature is done when:

1. The spec, plan, and tasks exist and the spec has independently testable
   user stories.
2. Acceptance tests derived from those stories pass without API keys.
3. `specs/openapi.yaml` and the FastAPI OpenAPI document agree on paths,
   methods, and the response content types the contract test checks.
4. `ruff check` and `ruff format --check` are clean.
5. README quickstart still works from Codespaces and from a local checkout.

## Governance

This constitution overrides convenience. Amendments are pull requests that
change this file and any template or feature spec the amendment affects.
Version bumps use semantic versions: a principle change is MAJOR, a new
constraint is MINOR, a clarification is PATCH.

**Version**: 1.0.0 | **Ratified**: 2026-12-01 | **Last Amended**: 2026-12-01
