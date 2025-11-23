from fastapi import FastAPI

app = FastAPI(title="LLM Bias Tribunal")


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    """Basic health check endpoint."""
    return {"status": "ok"}
