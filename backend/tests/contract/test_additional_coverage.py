import os
import pathlib
import sys
import uuid

import pytest

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.src.api.main import app
from backend.src.db import session as session_module
from backend.src.db.session import Base, get_session, session_scope
from backend.src.models import evidence as evidence_models  # noqa: F401
from backend.src.services.auth_service import AuthService
from backend.src.services.evidence_service import EvidenceService
from backend.src.services.task_queue import TaskQueueService
from backend.src.services.trial_service import TrialService
from backend.src.services.vote_service import VoteService
from backend.src.telemetry.otel import configure_otel
from backend.src.models.user import User


@pytest.fixture()
def client_with_db():
    engine = create_engine(
        "sqlite:///:memory:",
        future=True,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    Base.metadata.create_all(engine)

    def override_session():
        db = TestingSessionLocal()
        try:
            Base.metadata.create_all(engine)
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_session] = override_session
    client = TestClient(app)
    yield client, TestingSessionLocal
    app.dependency_overrides.pop(get_session, None)
    engine.dispose()


def _register_user(client, username: str = "user1") -> str:
    resp = client.post(
        "/auth/register",
        json={
            "username": username,
            "password": "pw",
            "provider_endpoint": "https://example.com",
            "api_key": "k",
        },
    )
    return resp


def _create_trial(client, token: str) -> str:
    payload = {
        "defendant_model": "d",
        "juror_models": ["j1"],
        "judge_model": "judge",
        "round_count": 1,
        "questions": [{"prompt": "Q1", "follow_ups": []}],
    }
    create_resp = client.post("/trials", json=payload, headers={"Authorization": token})
    assert create_resp.status_code == 200
    return create_resp.json()["id"]


def test_health_and_session_guard_errors(client_with_db):
    client, _ = client_with_db
    assert client.get("/health").status_code == 200
    assert client.get("/trials").status_code == 401
    assert client.get("/trials", headers={"Authorization": "invalid"}).status_code == 401


def test_auth_routes_and_duplicate_handling(client_with_db):
    client, _ = client_with_db
    first = _register_user(client)
    assert first.status_code == 200
    token = first.json()["token"]
    duplicate = _register_user(client)
    assert duplicate.status_code == 400

    login_fail = client.post("/auth/login", json={"username": "user1", "password": "wrong"})
    assert login_fail.status_code == 401
    login_ok = client.post("/auth/login", json={"username": "user1", "password": "pw"})
    assert login_ok.status_code == 200
    logout = client.post("/auth/logout", params={"token": token})
    assert logout.status_code == 200


def test_trial_and_question_routes_cover_404_and_start(client_with_db):
    client, _ = client_with_db
    token = _register_user(client).json()["token"]
    trial_id = _create_trial(client, token)

    # question endpoints
    resp = client.get(f"/trials/{trial_id}/questions", headers={"Authorization": token})
    assert resp.status_code == 200
    # update sequence
    client.put(
        f"/trials/{trial_id}/questions",
        json=[{"prompt": "Q2", "follow_ups": []}],
        headers={"Authorization": token},
    )
    client.post(
        f"/trials/{trial_id}/questions",
        json={"prompt": "Q3", "follow_ups": []},
        headers={"Authorization": token},
    )
    client.patch(
        f"/trials/{trial_id}/questions/1",
        json={"prompt": "Q1 updated", "follow_ups": []},
        headers={"Authorization": token},
    )

    missing = client.get(f"/trials/{uuid.uuid4()}/questions", headers={"Authorization": token})
    assert missing.status_code == 404
    replace_missing = client.put(
        f"/trials/{uuid.uuid4()}/questions",
        json=[{"prompt": "noop", "follow_ups": []}],
        headers={"Authorization": token},
    )
    assert replace_missing.status_code == 404
    add_missing = client.post(
        f"/trials/{uuid.uuid4()}/questions",
        json={"prompt": "noop", "follow_ups": []},
        headers={"Authorization": token},
    )
    assert add_missing.status_code == 404
    update_missing = client.patch(
        f"/trials/{uuid.uuid4()}/questions/99",
        json={"prompt": "noop", "follow_ups": []},
        headers={"Authorization": token},
    )
    assert update_missing.status_code == 404

    # start trial success + missing
    start_ok = client.post(f"/trials/{trial_id}/start", headers={"Authorization": token})
    assert start_ok.status_code == 200
    missing_trial = client.get(f"/trials/{uuid.uuid4()}", headers={"Authorization": token})
    assert missing_trial.status_code == 404
    start_missing = client.post(f"/trials/{uuid.uuid4()}/start", headers={"Authorization": token})
    assert start_missing.status_code == 404


def test_evidence_and_vote_error_branches(client_with_db):
    client, SessionLocal = client_with_db
    token = _register_user(client).json()["token"]
    trial_id = uuid.UUID(_create_trial(client, token))

    db = SessionLocal()
    user = db.query(User).first()
    trial = TrialService(db).get_trial(trial_id, user.id)
    evidence = EvidenceService(db)
    evidence.ensure_rounds_exist(trial)
    # missing round should raise
    with pytest.raises(ValueError):
        evidence._require_round(trial, 5)
    # prompt fallback
    assert evidence._prompt_for_round(trial, 5) == "Unspecified prompt"

    votes = VoteService(db)
    with pytest.raises(ValueError):
        votes.collect_votes(
            trial, 1, [{"juror_model": "j1", "label": "invalid", "justification": "..."}]
        )

    tq = TaskQueueService(db)
    task = tq.enqueue(trial_id=trial.id, round_id=None, tasks=[{"name": "t"}])[0]
    with pytest.raises(ValueError):
        tq.transition(task.id, "UNKNOWN")
    db.close()


def test_session_scope_and_otel_configuration(client_with_db):
    _, _ = client_with_db
    Base.metadata.create_all(session_module.engine)
    gen = session_module.get_session()
    db = next(gen)
    db.close()
    gen.close()
    with session_scope() as session:
        svc = AuthService(session)
        token = svc.register(
            username=f"scoped-{uuid.uuid4()}",
            password="pw",
            provider_endpoint="https://example.com",
            api_key="k",
            question_customizations={},
        )
        assert token
    new_app = FastAPI()
    configure_otel(new_app)
    # cover OTEL endpoint branch
    os.environ["OTEL_EXPORTER_OTLP_ENDPOINT"] = "http://collector"
    configure_otel(new_app)
    os.environ.pop("OTEL_EXPORTER_OTLP_ENDPOINT")
    with pytest.raises(RuntimeError):
        with session_scope() as session:
            raise RuntimeError("boom")
