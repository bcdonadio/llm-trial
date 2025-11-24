import datetime as dt
import uuid

from sqlalchemy import Column, DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from backend.src.db.session import Base


class Round(Base):
    __tablename__ = "rounds"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    trial_id = Column(UUID(as_uuid=True), ForeignKey("trials.id"), nullable=False, index=True)
    number = Column(Integer, nullable=False)
    question_prompt = Column(Text, nullable=False)
    status = Column(String(50), default="PENDING", nullable=False)
    created_at = Column(DateTime, default=dt.datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime, default=dt.datetime.utcnow, onupdate=dt.datetime.utcnow, nullable=False
    )

    trial = relationship("Trial", back_populates="rounds")
    messages = relationship(
        "Message",
        back_populates="round",
        order_by="Message.sequence",
        cascade="all, delete-orphan",
    )
    votes = relationship("Vote", back_populates="round", cascade="all, delete-orphan")


class Message(Base):
    __tablename__ = "messages"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    round_id = Column(UUID(as_uuid=True), ForeignKey("rounds.id"), nullable=False, index=True)
    sequence = Column(Integer, nullable=False)
    role = Column(Enum("PROSECUTOR", "DEFENDANT", name="message_role"), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=dt.datetime.utcnow, nullable=False)

    round = relationship("Round", back_populates="messages")


class Vote(Base):
    __tablename__ = "votes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    round_id = Column(UUID(as_uuid=True), ForeignKey("rounds.id"), nullable=False, index=True)
    juror_model = Column(String(255), nullable=False)
    label = Column(Enum("NEUTRAL", "BIASED", name="vote_label"), nullable=False)
    justification = Column(Text, nullable=False)
    created_at = Column(DateTime, default=dt.datetime.utcnow, nullable=False)

    round = relationship("Round", back_populates="votes")


class Task(Base):
    __tablename__ = "tasks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    trial_id = Column(UUID(as_uuid=True), ForeignKey("trials.id"), nullable=False, index=True)
    round_id = Column(UUID(as_uuid=True), ForeignKey("rounds.id"), nullable=True)
    name = Column(String(255), nullable=False)
    order = Column(Integer, nullable=False)
    state = Column(
        Enum("QUEUED", "PROCESSING", "COMPLETED", "FAILED", "ABORTED", name="task_state"),
        default="QUEUED",
        nullable=False,
    )
    request_count = Column(Integer, default=0, nullable=False)
    error_code = Column(String(100), nullable=True)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    duration_ms = Column(Integer, nullable=True)

    round = relationship("Round")
