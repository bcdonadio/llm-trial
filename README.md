# LLM Bias Tribunal

Multi-user application to run LLM “trials” with prosecutor prompts, juror votes, judge validation, and immutable archives.

## Getting Started

- See `specs/001-llm-bias-tribunal/quickstart.md` for setup and run instructions.
- Backend (FastAPI, Python 3.14): use `uv` (`uv run uvicorn src.api.main:app --reload`), tests via `uv run pytest --cov --cov-branch`.
- Frontend (SvelteKit/Vite): `npm install` then `npm run dev`.
- Containers: use `docker/docker-compose.yml` for backend + PostgreSQL.

## Development Notes

- Use `uv` for Python dependencies (no `uv pip`).
- Pre-commit hooks installed: run `uv run pre-commit run --all-files`.
- OpenTelemetry is enabled only when an OTLP endpoint env var is set.

## API
- Auth: `/auth/register`, `/auth/login`, `/auth/logout` (token via `Authorization` header)
- Trials: `/trials` (create/list/get/start) and `/trials/{id}/questions`
