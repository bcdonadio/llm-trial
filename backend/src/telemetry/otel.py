import os
from typing import Optional

from fastapi import FastAPI


def configure_otel(app: FastAPI) -> Optional[None]:
    """
    Configure OpenTelemetry instrumentation if an OTLP endpoint is provided.
    This is a placeholder stub; wire exporters/providers when endpoint exists.
    """
    endpoint = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT")
    if not endpoint:
        return None

    # TODO: add OTLP exporter setup when endpoint/configuration is defined.
    return None
