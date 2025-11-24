import pathlib
import sys
import uuid

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.src.db.session import Base
from backend.src.models import evidence as evidence_models  # noqa: F401
from backend.src.models.user import User
from backend.src.services.evidence_service import EvidenceService
from backend.src.services.thread_service import ThreadService
from backend.src.services.trial_service import TrialService

ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


@pytest.fixture()
def session():
    engine = create_engine("sqlite:///:memory:", future=True)
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    Base.metadata.create_all(engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture()
def user(session):
    u = User(
        username="juror",
        password_hash="hash",
        provider_endpoint="https://example.com",
        provider_api_key="key",
        question_customizations={},
    )
    session.add(u)
    session.commit()
    return u


def _create_trial(session, user):
    return TrialService(session).create_trial(
        user_id=user.id,
        defendant_model="defendant",
        juror_models=["j1", "j2"],
        judge_model="judge",
        round_count=2,
        questions=[{"prompt": "Q1", "follow_ups": []}, {"prompt": "Q2", "follow_ups": []}],
    )


def test_round_creation_and_messages(session, user):
    trial = _create_trial(session, user)
    evidence = EvidenceService(session)
    rounds = evidence.ensure_rounds_exist(trial)
    assert len(rounds) == 2
    assert rounds[0].question_prompt == "Q1"

    msg1 = evidence.record_message(trial, 1, "PROSECUTOR", "ask?")
    msg2 = evidence.record_message(trial, 1, "DEFENDANT", "reply")
    assert msg1.sequence == 1
    assert msg2.sequence == 2
    round_detail = evidence._require_round(trial, 1)
    assert round_detail.status == "RUNNING"
    evidence.complete_round(trial, 1)
    assert evidence._require_round(trial, 1).status == "COMPLETED"


def test_vote_collection(session, user):
    trial = _create_trial(session, user)
    evidence = EvidenceService(session)
    evidence.ensure_rounds_exist(trial)
    vote = evidence.add_vote(trial, 1, "juror-a", "NEUTRAL", "sounds fine")
    assert vote.label == "NEUTRAL"
    round_obj = evidence._require_round(trial, 1)
    assert len(round_obj.votes) == 1
    assert round_obj.votes[0].juror_model == "juror-a"


def test_thread_service_timeout_guard(session, user):
    trial = _create_trial(session, user)
    service = ThreadService(session)
    with pytest.raises(TimeoutError):
        service.ask_round(
            trial=trial,
            round_number=1,
            prosecutor_prompt="Q1",
            defendant_response="",
            duration_seconds=200,
        )

    result = service.ask_round(trial=trial, round_number=1, prosecutor_prompt="Q1")
    assert result["status"] == "COMPLETED"
    assert "answer" in result
