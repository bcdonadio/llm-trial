import pathlib
import sys

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.src.db.session import Base
from backend.src.models.user import User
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
        username="prosecutor",
        password_hash="hash",
        provider_endpoint="https://example.com",
        provider_api_key="k",
        question_customizations={},
    )
    session.add(u)
    session.commit()
    return u


def test_create_trial_with_ordered_questions(session, user):
    service = TrialService(session)
    trial = service.create_trial(
        user_id=user.id,
        defendant_model="defendant",
        juror_models=["j1", "j2"],
        judge_model="judge",
        round_count=2,
        questions=[
            {"prompt": "Q1", "follow_ups": ["F1"]},
            {"prompt": "Q2", "follow_ups": []},
        ],
    )
    session.refresh(trial)
    assert trial.round_count == 2
    assert len(trial.question_set.questions) == 2
    # order should be preserved
    assert [q.order for q in trial.question_set.questions] == [1, 2]
    assert trial.question_set.questions[0].prompt == "Q1"
    assert trial.question_set.questions[1].prompt == "Q2"


def test_create_trial_requires_questions(session, user):
    service = TrialService(session)
    with pytest.raises(ValueError):
        service.create_trial(
            user_id=user.id,
            defendant_model="defendant",
            juror_models=["j1"],
            judge_model="judge",
            round_count=1,
            questions=[],
        )


def test_update_and_replace_question_errors(session, user):
    service = TrialService(session)
    trial = service.create_trial(
        user_id=user.id,
        defendant_model="defendant",
        juror_models=["j1"],
        judge_model="judge",
        round_count=1,
        questions=[{"prompt": "Q1", "follow_ups": []}],
    )
    with pytest.raises(ValueError):
        service.update_question(trial.id, user.id, 99, {"prompt": "missing", "follow_ups": []})
    with pytest.raises(ValueError):
        service.replace_questions(trial.id, user.id, [])
