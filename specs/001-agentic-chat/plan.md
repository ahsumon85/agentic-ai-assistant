# Implementation Plan: Agentic chat with tools, memory, and documents

**Branch**: `cursor/spec-driven-starter-abd6` | **Date**: 2026-12-01 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-agentic-chat/spec.md`

## Summary

Ship a single FastAPI service that runs a LangGraph loop (retrieve → plan →
tools → self-check → respond), stores conversations and todos in Redis or
memory, indexes uploaded text in Chroma, and serves a phone-friendly chat
page. Tests script the LangChain chat model and inject weather HTTP.

## Technical Context

**Language/Version**: Python 3.12

**Primary Dependencies**: FastAPI, LangGraph, LangChain (`langchain-core`,
`langchain-openai`, `langchain-google-genai`), httpx, chromadb, redis,
pydantic-settings, PyYAML, uvicorn

**Storage**: Redis (optional) for conversations and todos; Chroma for document
chunks; in-memory fallbacks for tests

**Testing**: pytest. Ruff for lint and format. Contract test against
`specs/openapi.yaml`

**Target Platform**: Linux container, GitHub Codespaces, local CPython 3.12

**Project Type**: web-service with a static page on the same origin

**Performance Goals**: Interactive single-user chat. No throughput target.
A scripted acceptance turn finishes in well under a second.

**Constraints**: Tests and CI have no API keys. Default dev loop is one
process on port 8000. Mutating todos require `confirm`. Agent steps default
to 8. Uploads ≤ 1 MB, `.txt` / `.md` only. No `eval`.

**Scale/Scope**: One user, three tools, one HTML page, one feature slice.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Result |
| --- | --- |
| Spec before code | Pass. This plan follows `spec.md`. |
| Traceable requirement IDs | Pass. Tasks and tests cite `FR-00x`. |
| Safety before autonomy | Pass. Confirmation, step cap, revision cap, untrusted documents, AST calculator. |
| Tests without secrets | Pass. Scripted model, memory fallback, injected weather HTTP. |
| One small service | Pass. UI is static on the API origin. |
| Provider independence | Pass. Graph depends on `BaseChatModel` only. |

Post-design re-check: the same gates hold. No complexity exceptions.

## Project Structure

### Documentation (this feature)

```text
specs/001-agentic-chat/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/README.md      # canonical contract is specs/openapi.yaml
├── checklists/requirements.md
└── tasks.md
```

Product, agent, and tool specs stay at `specs/` because later features share
them.

### Source Code (repository root)

```text
src/agentic_assistant/
├── main.py                  # app factory, UI route
├── config.py
├── api/routes.py
├── api/schemas.py
├── agent/graph.py
├── agent/llm.py
├── agent/prompts.py
├── memory/store.py
├── rag/store.py
├── tools/
└── static/index.html
tests/
├── unit/
├── acceptance/
└── contract/
```

**Structure Decision**: Single Python package under `src/` plus `tests/` at
the repo root. The static page is package data so the Docker image and an
editable install serve the same file. Spec Kit's split frontend/backend tree
is unnecessary for one origin.

## Complexity Tracking

No constitution violations.
