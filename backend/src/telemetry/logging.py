import logging
import os


def configure_logging() -> None:
    """Configure application logging to stdout with basic formatting."""
    level = os.getenv("LOG_LEVEL", "INFO").upper()
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
