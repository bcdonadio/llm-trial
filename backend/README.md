# Backend Development Notes

- Use `uv` for dependency management and commands (e.g., `uv run ...`, `uv sync`).
- Do **not** use `uv pip`.
- Sample commands:
  - `uv run uvicorn src.api.main:app --reload`
  - `uv run pytest --cov --cov-branch`
  - `uv run ruff check .`
  - `uv run pyright`
