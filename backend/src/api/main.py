from fastapi import FastAPI

from backend.src.api.routes import auth, questions, trials
from backend.src.telemetry.logging import configure_logging
from backend.src.telemetry.otel import configure_otel

configure_logging()

app = FastAPI(title="LLM Bias Tribunal")
app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(trials.router, tags=["trials"])
app.include_router(questions.router, tags=["questions"])
configure_otel(app)


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    """Basic health check endpoint."""
    return {"status": "ok"}
