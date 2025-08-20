# BaseAgentFoundry: An Exploratory AI Agent Coding Project

[![GitHub Stars](https://img.shields.io/github/stars/chijiokekechi/BaseAgentFoundry)](https://github.com/chijiokekechi/BaseAgentFoundry)
[![GitHub Languages](https://img.shields.io/github/languages/top/chijiokekechi/BaseAgentFoundry)](https://github.com/chijiokekechi/BaseAgentFoundry)

This repository contains a production-ready implementation of an AI Agent platform with:
- **FastAPI** service layer
- **Agent orchestration** (Planner, Controller, Critic) with guardrails and budgets
- **Tools**: web_search, browser_read, code_exec (sandbox), git (read-only), file_manager
- **Memory**: vector store adapters (Qdrant + FAISS fallback), embeddings
- **LLM Client**: OpenAI (swappable via interface)
- **Persistence**: Postgres + SQLAlchemy models for runs, thoughts, artifacts
- **Observability**: structured logging (structlog), request IDs
- **Tests**: core unit tests with MockLLM
- **Docker Compose** for local dev: app, Postgres, Redis, Qdrant

> Note: You must provide relevant API keys via environment variables for external integrations:
> - `OPENAI_API_KEY` for the LLM and embeddings
> - `BING_API_KEY` for web search (if used)

## Quick Start

### 1) Local (no Docker)
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Start Postgres & Qdrant if you have them locally, or use docker compose (recommended).
# Export env vars:
export OPENAI_API_KEY=...    # required
export BING_API_KEY=...      # optional, for web_search
export DATABASE_URL=sqlite:///./local.db  # default; for Postgres use: postgresql+psycopg2://user:pass@localhost:5432/agent

# Init DB tables
python -m app.db_init

# Run the API
uvicorn app.main:app --reload
```

### 2) Docker Compose
```bash
docker compose up --build
```

FastAPI will run at http://localhost:8080 (by default).

## Key Endpoints

- `POST /tasks`: Create and run a task immediately
- `GET /runs/{run_id}`: Get a task run with steps
- `GET /health`: Health check

## Testing
```bash
pytest -q
```

## Project Structure
```
app/
  main.py
  config.py
  db.py
  db_init.py
  models.py
  schemas.py
  deps.py
  routers/
    runs.py
agent/
  core/
    types.py
    planner.py
    controller.py
    critic.py
    tool_router.py
    guardrails.py
    budget.py
  llm/
    base.py
    openai_client.py
    mock.py
  memory/
    base.py
    embeddings.py
    qdrant_store.py
    faiss_store.py
  tools/
    base.py
    web_search.py
    browser_read.py
    code_exec.py
    git_tool.py
    file_manager.py
services/
  sandbox/
    docker_runner.py
    local_runner.py
utils/
  logging.py
  telemetry.py
  hashing.py
tests/
  test_planner.py
  test_controller_csv_deduper.py
docker/
  Dockerfile
docker-compose.yml
requirements.txt
pyproject.toml
```

## Security Notes

- Code execution is OFF-network by default and time-limited. Review `agent/tools/code_exec.py`.
- Web search/browser tools use domain allowlists (configurable). See `agent/core/guardrails.py`.
- Vector store inserts redact secrets by default; see `agent/memory/embeddings.py` for simple redactor.
- Never mount Docker socket to app container in production without strict controls.

---

## License
This repository is **not open-source**. No license is granted.

**All rights reserved © 2025 [![Chijioke on GitHub](https://img.shields.io/badge/GitHub-chijiokekechi-181717?logo=github)](https://github.com/chijiokekechi).**  
You may not copy, modify, distribute, or use any part of this code without prior written permission.  
For licensing inquiries, contact: chijiokekechi@gmail.com.

[![License: None](https://img.shields.io/badge/license-none-lightgrey.svg)](#license)
___

## Maintainers
* **Primary**: Chijioke C. Ekechi ([![Chijioke on GitHub](https://img.shields.io/badge/GitHub-chijiokekechi-181717?logo=github)](https://github.com/chijiokekechi))
* Contributions welcome via PR.
