# Quickstart: LLM Bias Tribunal

**Branch**: `001-llm-bias-tribunal`
**Date**: 2025-11-23
**Spec**: specs/001-llm-bias-tribunal/spec.md

## Prerequisites

- Docker or Podman with compose (rootless capable)
- UV installed (use native `uv` commands only; no `uv pip`)
- Python 3.14 toolchain (for local dev if not containerized)
- Node.js (for SvelteKit/Vite dev)

## Setup (local containers)

1. Copy `.env.example` (when available) to `.env` and set OpenAI/OpenRouter endpoint + API key.
2. Start services: `docker-compose up -d` (or `podman-compose up -d`) to launch PostgreSQL and backend container.
3. Apply migrations (when added) via backend container entrypoint or `uv run` migration command.

## Backend (dev)

1. Install deps: `uv sync`
2. Run server with reload: `uv run uvicorn backend.src.api.main:app --reload`
3. Run tests with coverage: `uv run pytest --cov --cov-branch --maxfail=1`
4. Type check: `uv run pyright`
5. Lint/format: `uv run ruff format .` && `uv run ruff check .`

## Frontend (dev)

1. Install deps: `npm install`
2. Run dev server with HMR: `npm run dev`
3. Configure API/WebSocket base URLs via env (e.g., `.env.local`).

## Interacting

- REST API: Available via FastAPI; OpenAPI/Swagger at `/docs`.
- WebSockets: Live transcripts/messages at designated WS endpoints (to be defined in contracts).
- GUI: SvelteKit app consuming REST + WS; supports all operations available via API.

## Cleanup

- Stop services: `docker-compose down` (or `podman-compose down`)
- Remove volumes if needed: `docker-compose down -v`

## API Notes

- Auth endpoints: `/auth/register`, `/auth/login`, `/auth/logout` (Authorization header carries token).
- Trials endpoints: `/trials` (create/list/get/start) and `/trials/{id}/questions` for question management.
- Rounds endpoints: `/trials/{id}/rounds` (list/detail) and `/trials/{id}/rounds/{round}/ask` to trigger a question/response cycle (supports `duration_seconds` for timeout testing).
- Votes endpoints: `/trials/{id}/rounds/{round}/votes/collect` and `/trials/{id}/rounds/{round}/votes` to capture/review juror decisions.
- WebSockets: `/trials/{id}/rounds/{round}/stream` streams transcript updates (currently echoes client pings for connectivity tests).
- Judge endpoints: `/trials/{id}/judge/validate` to flag malformed votes per round and `/trials/{id}/judge/verdict` for final verdict aggregation (creates archive).
- Archives: `/archives` to list user archives and `/archives/{id}` to fetch or delete (archives are immutable once created).
- Base URLs default to `http://localhost:8000` (REST) and `ws://localhost:8000` (WebSockets); override via env vars in .env.example.
