> **This repository is obsolete and read-only.** It has been replaced by [agentic-ai-platform](https://github.com/ahsumon85/agentic-ai-platform). New specs, cards, and development happen there.

# Agentic AI Assistant

A spec-driven chat assistant: FastAPI, a LangGraph loop, three tools, Redis
or in-memory conversation state, and retrieval over notes you upload. It is a
portfolio project for Ahasan Habib, a backend engineer, and it is meant to run
from a laptop or from a phone through GitHub Codespaces.

One process serves the API and the chat page on port 8000. `pytest` does not
need an API key.

## Architecture

```mermaid
flowchart LR
  UI["Chat page /"] --> API[FastAPI]
  API --> Agent["LangGraph loop"]
  Agent --> LLM["Chat model<br/>OpenAI or Gemini"]
  Agent --> Tools["calculator · weather · todo"]
  Tools --> Meteo[Open-Meteo]
  Agent --> Mem[Conversation and todos]
  Mem --> Redis["Redis or in-memory"]
  Agent --> RAG[Document index]
  RAG --> Chroma["Chroma + hash embedding"]
```

The loop is retrieve → plan → tools → self-check → respond. Mutating todo
actions wait for `confirm: true`. The loop stops at a step cap. Details are
in [`specs/agent.md`](specs/agent.md).

## Spec-driven workflow

The constitution is [`.specify/memory/constitution.md`](.specify/memory/constitution.md).
Specs are the source of truth. Tests name the requirement they prove.

| Spec | What it locks |
| --- | --- |
| [`specs/product.md`](specs/product.md) | Purpose, users, capabilities, non-goals, safety |
| [`specs/openapi.yaml`](specs/openapi.yaml) | HTTP contract, including the SSE events |
| [`specs/agent.md`](specs/agent.md) | The agent loop, limits, and errors |
| [`specs/tools/`](specs/tools/) | One file per tool: inputs, outputs, errors, when to use |
| [`specs/001-agentic-chat/`](specs/001-agentic-chat/) | First feature: `spec.md`, `plan.md`, `tasks.md` |

Adding a feature:

1. **Spec.** Add `specs/00N-short-name/spec.md` with user stories and `FR-` ids. Update `product.md`, `openapi.yaml`, `agent.md`, or `specs/tools/` when the behavior is shared.
2. **Plan.** Write `plan.md` (and `research.md` / `data-model.md` when the design has a real choice). Check it against the constitution.
3. **Tasks.** Break the plan into `tasks.md`, grouped by user story, with file paths.
4. **Tests.** Add a pytest that cites the `FR-` id and fails for the missing behavior. Mock the chat model. Do not call a provider.
5. **Code.** Implement until that test and the contract test pass. `ruff check` and `ruff format --check` stay clean.

```mermaid
flowchart LR
  constitution[Constitution] --> spec[spec.md]
  spec --> plan[plan.md]
  plan --> tasks[tasks.md]
  tasks --> tests[pytest]
  tests --> code[Implementation]
```

## Quickstart: Codespaces

1. On the GitHub repo, choose **Code → Codespaces → Create**. The devcontainer installs the package and forwards port 8000.
2. In the terminal:

```bash
pytest
cp .env.example .env
# set OPENAI_API_KEY or GOOGLE_API_KEY, and LLM_PROVIDER if you use Gemini
assistant
```

3. Open the forwarded port. The page is one column, so it is usable in a phone browser pointed at that port.

`GET /health` reports `llm_configured: false` until a key is present. You can run the tests and read the specs with no key.

## Quickstart: local

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
cp .env.example .env
assistant
```

Open <http://localhost:8000>.

Redis and a persistent Chroma directory are optional. Uncomment `REDIS_URL` and `CHROMA_PATH` in `.env` when you want them. If Redis is configured but down, the process logs a warning and uses memory.

Docker Compose starts Redis and the API:

```bash
docker compose up --build
```

Keys are taken from the shell or from a `.env` file next to the compose file. They are not baked into the image.

## Tests

```bash
ruff check src tests
ruff format --check src tests
pytest
```

Acceptance tests script a LangChain chat model. The weather tool takes an injected HTTP getter. CI runs the same commands and does not receive provider keys.

## Safety

This version has no authentication. Keep it on localhost or inside a private Codespace.

- Todo `add`, `complete`, and `delete` do not run unless that request sets `confirm` (the **Confirm changes** checkbox).
- The agent stops after `AGENT_MAX_STEPS` (default 8).
- Uploaded notes are untrusted data. The system prompt says so.
- The calculator only evaluates an arithmetic AST. It does not call `eval`.
- Uploads are UTF-8 `.txt` or `.md`, at most 1 MB.

## Roadmap

- Stream provider tokens, not only chunks of the final answer.
- Swap the hashing embedding for a neural model behind the same document store.
- Optional pgvector when a Postgres service is worth it.
- PDF upload.
- Auth before any shared deployment.
- More tools, each starting as a file in `specs/tools/`.
- A small eval set of scripted conversations checked in CI.

## License

[MIT](LICENSE). Copyright 2026 Ahasan Habib.
