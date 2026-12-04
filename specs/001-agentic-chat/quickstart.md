# Quickstart: 001-agentic-chat

Canonical narrative and the architecture diagram live in the root `README.md`.
This file is the feature-local command list.

## Tests (no API keys)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
ruff check src tests
ruff format --check src tests
pytest
```

## Chat page

```bash
cp .env.example .env
# set OPENAI_API_KEY or GOOGLE_API_KEY and LLM_PROVIDER
assistant
# open http://localhost:8000
```

`GET /health` returns `llm_configured: false` until a key is set. `pytest`
does not need this file.

## Docker

```bash
docker compose up --build
```

Compose starts Redis and the API. The API uses Redis for memory and a Chroma
directory on a volume. Keys are read from the shell or from `.env` beside the
compose file.

## Codespaces

The devcontainer installs `.[dev]` after create and forwards port 8000.
Run `pytest`, then `assistant`, and open the forwarded port. The page is a
single column so it is usable from a phone browser on that port.
