import datetime as dt
import uuid

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.types import JSON

from backend.src.db.session import Base


def _json():
    return JSON


class JudgeReview(Base):
    __tablename__ = "judge_reviews"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    trial_id = Column(UUID(as_uuid=True), ForeignKey("trials.id"), nullable=False, index=True)
    round_number = Column(Integer, nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=dt.datetime.utcnow, nullable=False)

    trial = relationship("Trial", back_populates="judge_reviews")


class Archive(Base):
    __tablename__ = "archives"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    trial_id = Column(UUID(as_uuid=True), ForeignKey("trials.id"), nullable=False, unique=True)
    payload = Column(_json(), nullable=False)
    created_at = Column(DateTime, default=dt.datetime.utcnow, nullable=False)

    trial = relationship("Trial", back_populates="archive")
