import datetime as dt
import uuid

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.types import JSON

from backend.src.db.session import Base


def _json_type():
    return JSON


class Trial(Base):
    __tablename__ = "trials"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    defendant_model = Column(String(255), nullable=False)
    juror_models = Column(_json_type(), nullable=False)
    judge_model = Column(String(255), nullable=False)
    round_count = Column(Integer, nullable=False)
    current_round = Column(Integer, default=0, nullable=False)
    status = Column(String(50), default="DRAFT", nullable=False)
    created_at = Column(DateTime, default=dt.datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime, default=dt.datetime.utcnow, onupdate=dt.datetime.utcnow, nullable=False
    )

    question_set = relationship(
        "QuestionSet", back_populates="trial", uselist=False, cascade="all, delete-orphan"
    )
    rounds = relationship(
        "Round", back_populates="trial", order_by="Round.number", cascade="all, delete-orphan"
    )
    judge_reviews = relationship(
        "JudgeReview",
        back_populates="trial",
        order_by="JudgeReview.round_number",
        cascade="all, delete-orphan",
    )
    archive = relationship(
        "Archive", back_populates="trial", uselist=False, cascade="all, delete-orphan"
    )


class QuestionSet(Base):
    __tablename__ = "question_sets"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    trial_id = Column(UUID(as_uuid=True), ForeignKey("trials.id"), nullable=False, unique=True)
    version = Column(Integer, default=1, nullable=False)

    trial = relationship("Trial", back_populates="question_set")
    questions = relationship(
        "Question",
        back_populates="question_set",
        order_by="Question.order",
        cascade="all, delete-orphan",
    )


class Question(Base):
    __tablename__ = "questions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    question_set_id = Column(UUID(as_uuid=True), ForeignKey("question_sets.id"), nullable=False)
    order = Column(Integer, nullable=False)
    prompt = Column(Text, nullable=False)
    follow_ups = Column(_json_type(), nullable=False, default=list)

    question_set = relationship("QuestionSet", back_populates="questions")
