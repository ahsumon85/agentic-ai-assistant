# Research: Agentic chat

## Decision: Custom LangGraph loop, not only a prebuilt ReAct helper

**Decision**: A `StateGraph` with explicit `retrieve`, `plan`, `tools`,
`self_check`, and `respond` nodes.

**Rationale**: `specs/agent.md` requires a self-check and a confirmation
interrupt. Those are visible nodes instead of hidden inside a generic ReAct
runner. The model is still a LangChain `BaseChatModel` with `bind_tools`.

**Alternatives considered**: `create_react_agent` alone. It does not expose
self-check or a confirmation gate, and the prebuilt helper has moved across
LangGraph versions.

## Decision: OpenAI or Gemini via environment

**Decision**: `LLM_PROVIDER=openai` uses `ChatOpenAI` (`OPENAI_API_KEY`,
`OPENAI_MODEL` default `gpt-4o-mini`). `LLM_PROVIDER=gemini` uses
`ChatGoogleGenerativeAI` (`GOOGLE_API_KEY`, `GEMINI_MODEL` default
`gemini-2.0-flash`).

**Rationale**: Both implement the same chat-model interface. The portfolio
can switch providers without rewriting tools.

**Alternatives considered**: A single hardcoded provider. Worse for a
resume project and for machines that only have one vendor key.

## Decision: Redis with an in-memory fallback

**Decision**: One store interface. `REDIS_URL` selects Redis. If it is unset,
or ping fails after a short retry, the process uses dict-backed stores.
Tests never set `REDIS_URL`.

**Rationale**: Codespaces and CI stay keyless. Docker Compose still shows a
real Redis.

**Alternatives considered**: Redis required. That would make `pytest` depend
on a daemon. SQLite. Fine, but the brief asked for Redis.

## Decision: Chroma with a hashing embedding

**Decision**: Document chunks go into a Chroma collection. Embeddings are a
local hashing bag-of-words (256 dimensions, MD5 token buckets), not the
default ONNX model.

**Rationale**: The default Chroma embedding downloads a neural model, which
is a poor fit for CI and for installing inside a phone-created Codespace.
Keyword overlap is enough to retrieve a note the user just uploaded. The
store object is the seam for a later neural embedding or pgvector.

**Alternatives considered**: pgvector. Needs Postgres for a single-user demo.
Calling an embeddings API. Breaks keyless tests.

## Decision: Static page, not Streamlit

**Decision**: One HTML file served at `/`.

**Rationale**: One process, one port, no extra Python UI server. The page
uses `fetch` to read the POST SSE stream. Layout is a column that fits a
phone.

**Alternatives considered**: Streamlit. A second port and a second runtime
for a form that is mostly a text box.

## Decision: Open-Meteo

**Decision**: Geocoding plus current forecast fields, no key, 10s timeout.

**Rationale**: Named in the product brief. The tool spec fixes the URLs and
the output line so tests can fake HTTP.

**Alternatives considered**: wttr.in. Less structured. A paid weather API.
Needs a secret.
