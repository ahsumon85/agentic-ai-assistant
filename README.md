# Agentic AI Assistant

Spec-driven chat assistant. This branch is the project skeleton: settings, the
LangChain provider switch (OpenAI or Gemini), and `GET /health`.

The constitution and specs are in `.specify/` and `specs/`. The agent loop,
tools, memory, retrieval, and the chat page land in the following pull requests.

## Run the checks

```bash
pip install -e ".[dev]"
ruff check src tests
ruff format --check src tests
pytest
```

## Run the API

```bash
cp .env.example .env
# optional: set OPENAI_API_KEY or GOOGLE_API_KEY
assistant
```

`GET /health` is `llm_configured: false` until a key is present. Chat is not on this branch yet.

Docker Compose and the Codespaces devcontainer are included. Redis in Compose is ready for the memory pull request; this process still keeps health state in memory.
