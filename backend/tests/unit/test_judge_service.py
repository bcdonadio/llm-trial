import pathlib
import sys
import uuid

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.src.db.session import Base
from backend.src.models import evidence as evidence_models  # noqa: F401
from backend.src.models import judge as judge_models  # noqa: F401
from backend.src.models.user import User
from backend.src.services.evidence_service import EvidenceService
from backend.src.services.judge_service import JudgeService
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
def trial(session):
    user = User(
        username="judge",
        password_hash="hash",
        provider_endpoint="https://example.com",
        provider_api_key="key",
        question_customizations={},
    )
    session.add(user)
    session.commit()
    return TrialService(session).create_trial(
        user_id=user.id,
        defendant_model="defendant",
        juror_models=["j1"],
        judge_model="judge",
        round_count=1,
        questions=[{"prompt": "Q1", "follow_ups": []}],
    )


def test_validate_votes_flags_missing(trial, session):
    evidence = EvidenceService(session)
    evidence.ensure_rounds_exist(trial)
    evidence.add_vote(trial, 1, "j1", "NEUTRAL", "")
    result = JudgeService(session).validate_votes(trial, 1)
    assert result["status"] == "NEEDS_CORRECTION"
    assert any(c["issue"] == "Missing justification" for c in result["corrections"])


def test_validate_votes_accepts_complete(trial, session):
    evidence = EvidenceService(session)
    evidence.ensure_rounds_exist(trial)
    evidence.add_vote(trial, 1, "j1", "BIASED", "reason")
    result = JudgeService(session).validate_votes(trial, 1)
    assert result["status"] == "ACCEPTED"
    assert result["corrections"] == []


def test_validate_votes_reuses_archive_data(trial, session):
    evidence = EvidenceService(session)
    evidence.ensure_rounds_exist(trial)
    evidence.add_vote(trial, 1, "j1", "NEUTRAL", "ok")
    # second validate call should append another review
    service = JudgeService(session)
    first = service.validate_votes(trial, 1)
    second = service.validate_votes(trial, 1)
    assert second["status"] == "ACCEPTED"
