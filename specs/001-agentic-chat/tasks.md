---
description: "Task list for the agentic chat feature"
---

# Tasks: Agentic chat with tools, memory, and documents

**Input**: Design documents from `/specs/001-agentic-chat/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: Required. Constitution IV and the feature spec ask for acceptance
tests that cite `FR-` ids and run without API keys. Write the test in the
same change as the behavior it locks.

**Organization**: Setup, foundation, then one phase per user story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: User story from spec.md (US1–US7)

## Phase 1: Setup

**Purpose**: Project skeleton a Codespace can install

- [x] T001 Create the `src/agentic_assistant` package, `pyproject.toml`, Ruff, and pytest config
- [x] T002 Add `.gitignore`, `.env.example`, MIT `LICENSE`, and `.python-version`
- [x] T003 [P] Add Dockerfile, docker-compose.yml, GitHub Actions CI, and `.devcontainer/devcontainer.json`

---

## Phase 2: Foundational

**Purpose**: Blocks every story. No story work before this.

- [x] T004 Settings in `src/agentic_assistant/config.py` (provider, Redis, Chroma, step caps) — FR-012, FR-013
- [x] T005 [P] Memory and todo store interface plus Redis and in-memory backends in `src/agentic_assistant/memory/store.py` — FR-012
- [x] T006 [P] Chroma document index with the hashing embedding in `src/agentic_assistant/rag/store.py` — FR-009, FR-010
- [x] T007 LLM factory in `src/agentic_assistant/agent/llm.py` — FR-013
- [x] T008 FastAPI app factory and error schema in `src/agentic_assistant/main.py` and `src/agentic_assistant/api/schemas.py`
- [x] T009 System prompt with the untrusted-document rule in `src/agentic_assistant/agent/prompts.py` — FR-010

**Checkpoint**: Stores and the app factory construct without a network call.

---

## Phase 3: User Story 1 - Stream a chat reply (Priority: P1)

**Goal**: SSE chat turn with plan and self-check.

**Independent Test**: `tests/acceptance/test_chat.py` with a scripted model.

- [x] T010 [P] [US1] Acceptance test for the SSE sequence in `tests/acceptance/test_chat.py` — FR-001
- [x] T011 [P] [US1] Acceptance test for HTTP 503 when no model is configured — FR-011
- [x] T012 [US1] LangGraph loop in `src/agentic_assistant/agent/graph.py` — FR-005
- [x] T013 [US1] `POST /chat` SSE route in `src/agentic_assistant/api/routes.py` — FR-001

**Checkpoint**: A scripted turn streams `meta`, `status`, `token`, `done`.

---

## Phase 4: User Story 2 - Remember and manage a conversation (Priority: P1)

**Goal**: Multi-turn memory, GET, DELETE, 404.

**Independent Test**: `tests/acceptance/test_conversations.py`

- [x] T014 [P] [US2] Acceptance tests for replay, GET, DELETE, and unknown ids — FR-002, FR-003, FR-004
- [x] T015 [US2] Persist and reload conversations from the chat route — FR-003, FR-004
- [x] T016 [P] [US2] Unit test Redis-shaped serialization with a fake client in `tests/unit/test_memory.py` — FR-012

---

## Phase 5: User Story 3 - Use the calculator (Priority: P1)

**Goal**: Safe arithmetic tool on the plan → tools path.

**Independent Test**: `tests/unit/test_calculator.py` and the calculator turn in `tests/acceptance/test_chat.py`

- [x] T017 [P] [US3] Unit tests for allowed and rejected expressions — FR-006
- [x] T018 [US3] Calculator tool in `src/agentic_assistant/tools/calculator.py` — FR-006
- [x] T019 [US3] Acceptance test that `(2+3)*4` emits tool output `20` — FR-006

---

## Phase 6: User Story 4 - Look up the weather (Priority: P2)

**Goal**: Open-Meteo tool with an injected getter.

**Independent Test**: `tests/unit/test_weather.py` and `tests/acceptance/test_chat.py`

- [x] T020 [P] [US4] Unit tests for a hit and for location-not-found, no network — FR-007
- [x] T021 [US4] Weather tool in `src/agentic_assistant/tools/weather.py` — FR-007

---

## Phase 7: User Story 5 - Manage todos safely (Priority: P2)

**Goal**: Todo CRUD with confirmation on mutations.

**Independent Test**: `tests/acceptance/test_safety.py` and `tests/unit/test_todos.py`

- [x] T022 [P] [US5] Unit tests for add, list, complete, delete, and errors — FR-008
- [x] T023 [US5] Todo tool in `src/agentic_assistant/tools/todos.py` — FR-008
- [x] T024 [US5] Confirmation gate in the graph and acceptance tests for confirm true and false — FR-008

---

## Phase 8: User Story 6 - Ask about an uploaded document (Priority: P2)

**Goal**: Upload text and retrieve it on a later turn.

**Independent Test**: `tests/acceptance/test_documents.py`

- [x] T025 [P] [US6] Acceptance tests for 201, retrieval, and 400 — FR-009, FR-010
- [x] T026 [US6] `POST /documents` and the retrieve node — FR-009, FR-010
- [x] T027 [P] [US6] Unit test that the system prompt labels documents untrusted — FR-010

---

## Phase 9: User Story 7 - Health and the chat page (Priority: P3)

**Goal**: `/health` and a phone-width page.

**Independent Test**: `tests/acceptance/test_health_and_ui.py`

- [x] T028 [P] [US7] Tests for `/health` and the HTML controls — FR-011, FR-014
- [x] T029 [US7] Static page in `src/agentic_assistant/static/index.html` — FR-014

---

## Phase 10: Polish

- [x] T030 [P] Contract test in `tests/contract/test_openapi_contract.py` — SC-002
- [x] T031 [P] Unit tests for the step limit and the revision cap — FR-005
- [x] T032 README with architecture diagram, spec workflow, Codespaces and local quickstart, and roadmap
- [x] T033 Run ruff and pytest and fix failures — SC-001, SC-005

---

## Dependencies & Execution Order

### Phase Dependencies

- Setup (Phase 1) → Foundational (Phase 2) → user stories in priority order.
- US1 blocks US2–US6 because they share the chat route and the graph.
- US3, US4, and US5 can proceed in parallel after US1.
- US7 can proceed after the app factory (Phase 2).
- Polish runs after the stories it asserts.

### Parallel Opportunities

- T003, T005, T006, and the test tasks marked [P] touch different files.

## Implementation Strategy

MVP is US1–US3: streamed chat, memory, calculator. US4–US7 add weather,
confirmation, documents, and the page. This repository delivers all of them
in the starter so `pytest` covers the spec as written.
