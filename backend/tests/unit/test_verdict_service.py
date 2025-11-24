import pathlib
import sys

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.src.db.session import Base
from backend.src.models import evidence as evidence_models  # noqa: F401
from backend.src.models import judge as judge_models  # noqa: F401
from backend.src.models.user import User
from backend.src.services.evidence_service import EvidenceService
from backend.src.services.trial_service import TrialService
from backend.src.services.verdict_service import VerdictService

ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _setup_session():
    engine = create_engine("sqlite:///:memory:", future=True)
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    Base.metadata.create_all(engine)
    return TestingSessionLocal()


def test_verdict_creates_archive_and_reuses_it():
    db = _setup_session()
    user = User(
        username="verdict",
        password_hash="hash",
        provider_endpoint="https://example.com",
        provider_api_key="key",
        question_customizations={},
    )
    db.add(user)
    db.commit()
    trial = TrialService(db).create_trial(
        user_id=user.id,
        defendant_model="defendant",
        juror_models=["j1"],
        judge_model="judge",
        round_count=1,
        questions=[{"prompt": "Q1", "follow_ups": []}],
    )
    evidence = EvidenceService(db)
    evidence.ensure_rounds_exist(trial)
    evidence.add_vote(trial, 1, "j1", "BIASED", "concern")
    service = VerdictService(db)
    summary = service.final_verdict(trial)
    assert summary["biased"] == 1
    # calling again should reuse existing archive, not raise
    summary2 = service.final_verdict(trial)
    assert summary2 == summary
    db.close()
