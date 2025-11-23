# Implementation Plan: LLM Bias Tribunal

**Branch**: `001-llm-bias-tribunal` | **Date**: 2025-11-23 | **Spec**: specs/001-llm-bias-tribunal/spec.md  
**Input**: Feature specification from `/specs/001-llm-bias-tribunal/spec.md`

## Summary

Deliver a multi-user LLM “trial” application where a prosecutor runs multi-round questioning against a defendant LLM, juror LLMs vote neutral/biased with justifications, a judge LLM validates per round, and a final verdict is issued and archived (immutable, user-deletable). Backend: typed Python 3.14 with FastAPI/uvicorn, OpenAI v1-compatible client (OpenRouter default), PostgreSQL via SQLAlchemy, WebSockets for live updates, REST + OpenAPI for all actions. Frontend: SvelteKit with Vite HMR consuming REST/WebSocket APIs. Tests: pytest + pytest-cov + pytest-xdist; lint/format with ruff; types with pyright; package management with uv; containers managed rootlessly via docker/podman-compose.

## Technical Context

**Language/Version**: Python 3.14 (typed)  
**Primary Dependencies**: FastAPI, uvicorn, SQLAlchemy, official OpenAI Python client (OpenRouter default, any OpenAI v1 endpoint), WebSockets, SvelteKit + Vite (frontend), ruff, pyright, pytest + pytest-cov + pytest-xdist, pydebug  
**Storage**: PostgreSQL (single source of truth; SQLAlchemy ORM)  
**Testing**: pytest with coverage (line+branch) + pytest-xdist; ruff for lint/format; pyright for types  
**Target Platform**: Rootless containers (backend + PostgreSQL) orchestrated by docker-compose or podman-compose; browser frontend consuming REST/WebSockets  
**Project Type**: Web app with backend + frontend  
**Performance Goals**: LLM responses/juror votes honor 60s timeout with one retry; **NEEDS CLARIFICATION**: target concurrent trials/users and throughput expectations  
**Constraints**: 100% line/branch coverage; immutable completed trials; per-user isolated state; credentials encrypted/masked; UV as sole package manager (no `uv pip`); rootless containers; live WebSocket updates; REST API parity with GUI  
**Scale/Scope**: Multi-user, multi-trial; **NEEDS CLARIFICATION**: expected active users/trials and archive data volume

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- Clarity: Explicit service/API boundaries, typed models, small composable units; reject hidden side effects. ✅
- Testability: Dependency injection for LLM clients, DB session factories, messaging; deterministic seams for juror/defendant/judge simulations. ✅
- Coverage: Commit to 100% line AND branch coverage via pytest + pytest-cov; enforce in CI with reports. ✅
- Documentation: Update README (run/book), spec/plan/data-model/quickstart/contracts, and API docs (OpenAPI/Swagger) with each change. ✅
- Performance discipline: Baseline and measure before optimizations; defer tuning until correctness/tests/docs are complete. ✅

## Project Structure

### Documentation (this feature)

```text
specs/001-llm-bias-tribunal/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
└── tasks.md              # via /speckit.tasks
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── api/              # FastAPI routes (REST + WebSockets)
│   ├── services/         # Trial orchestration, LLM adapters, task queueing
│   ├── models/           # Pydantic/ORM models
│   ├── db/               # SQLAlchemy setup
│   └── telemetry/        # logging/metrics hooks
├── tests/
│   ├── unit/
│   ├── integration/
│   └── contract/

frontend/
├── src/
│   ├── components/
│   ├── routes/           # SvelteKit pages
│   └── services/         # API/WebSocket clients
└── tests/

docker/
├── docker-compose.yml (or podman-compose)
├── backend.Dockerfile (rootless)
└── postgres.Dockerfile (if customized)
```

**Structure Decision**: Web app split into backend (FastAPI) and frontend (SvelteKit), each with unit/integration/contract tests; containerized backend + PostgreSQL managed via compose; WebSocket + REST clients in frontend services.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| None | N/A | N/A |
