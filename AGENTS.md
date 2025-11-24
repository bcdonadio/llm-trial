# llm-trial Development Guidelines

Auto-generated from all feature plans. Last updated: 2025-11-23

## Active Technologies

- Python 3.14 (typed) + FastAPI, uvicorn, SQLAlchemy, official OpenAI Python client (OpenRouter default, any OpenAI v1 endpoint), WebSockets, SvelteKit + Vite (frontend), ruff, pyright, pytest + pytest-cov + pytest-xdist, pydebug (001-llm-bias-tribunal)
- PostgreSQL (single source of truth; SQLAlchemy ORM) (001-llm-bias-tribunal)
- Python 3.14 for tooling; existing JS/TS (SvelteKit) unaffected. + `pymarkdownlnt` via `pre-commit`; existing tooling (ruff, pytest) unchanged. (002-markdown-lint)
- N/A (lint configuration and reports only). (002-markdown-lint)

- (001-llm-bias-tribunal)

## Project Structure

```text
backend/
frontend/
tests/
```

## Commands

### Add commands for

## Code Style

: Follow standard conventions

## Recent Changes

- 002-markdown-lint: Added Python 3.14 for tooling; existing JS/TS (SvelteKit) unaffected. + `pymarkdownlnt` via `pre-commit`; existing tooling (ruff, pytest) unchanged.
- 001-llm-bias-tribunal: Added Python 3.14 (typed) + FastAPI, uvicorn, SQLAlchemy, official OpenAI Python client (OpenRouter default, any OpenAI v1 endpoint), WebSockets, SvelteKit + Vite (frontend), ruff, pyright, pytest + pytest-cov + pytest-xdist, pydebug

- 001-llm-bias-tribunal: Added

<!-- MANUAL ADDITIONS START -->
<!-- MANUAL ADDITIONS END -->
