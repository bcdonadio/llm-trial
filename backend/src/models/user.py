import datetime as dt
import uuid

from sqlalchemy import Column, DateTime, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.types import JSON

from backend.src.db.session import Base


def _json_type():
    # Use JSONB when available (PostgreSQL), fallback to JSON otherwise.
    try:
        return JSONB
    except Exception:  # pragma: no cover - fallback for non-psql
        return JSON


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    session_token = Column(String(255), nullable=True, index=True)
    provider_endpoint = Column(Text, nullable=False)
    provider_api_key = Column(Text, nullable=False)
    question_customizations = Column(_json_type(), nullable=True)
    created_at = Column(DateTime, default=dt.datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime, default=dt.datetime.utcnow, onupdate=dt.datetime.utcnow, nullable=False
    )
