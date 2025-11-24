import pathlib
import sys
import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.src.api.main import app
from backend.src.db.session import Base, get_session
from backend.src.models import evidence as evidence_models  # noqa: F401
from backend.src.services.auth_service import AuthService


@pytest.fixture()
def client():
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

    # seed user
    db = TestingSessionLocal()
    service = AuthService(db)
    token = service.register(
        username="trialuser",
        password="pw",
        provider_endpoint="https://example.com",
        api_key="k",
        question_customizations={},
    )
    db.close()
    c = TestClient(app)
    yield c, token
    app.dependency_overrides.pop(get_session, None)
    engine.dispose()


def _create_trial(client, token):
    payload = {
        "defendant_model": "defendant",
        "juror_models": ["j1", "j2"],
        "judge_model": "judge",
        "round_count": 1,
        "questions": [
            {"prompt": "Q1", "follow_ups": ["F1"]},
        ],
    }
    resp = client.post("/trials", json=payload, headers={"Authorization": token})
    assert resp.status_code == 200
    return resp.json()["id"]


def test_rounds_and_votes_flow(client):
    client, token = client
    trial_id = _create_trial(client, token)

    list_resp = client.get(f"/trials/{trial_id}/rounds", headers={"Authorization": token})
    assert list_resp.status_code == 200
    rounds = list_resp.json()
    assert len(rounds) == 1

    ask_resp = client.post(
        f"/trials/{trial_id}/rounds/1/ask",
        json={"prompt": "Q1"},
        headers={"Authorization": token},
    )
    assert ask_resp.status_code == 200
    detail_resp = client.get(f"/trials/{trial_id}/rounds/1", headers={"Authorization": token})
    assert detail_resp.status_code == 200
    detail = detail_resp.json()
    assert detail["status"] == "COMPLETED"
    assert len(detail["messages"]) == 2

    vote_payload = [
        {"juror_model": "j1", "label": "neutral", "justification": "ok"},
        {"juror_model": "j2", "label": "biased", "justification": "issue"},
    ]
    vote_resp = client.post(
        f"/trials/{trial_id}/rounds/1/votes/collect",
        json=vote_payload,
        headers={"Authorization": token},
    )
    assert vote_resp.status_code == 200
    votes = vote_resp.json()
    assert len(votes) == 2

    list_votes = client.get(f"/trials/{trial_id}/rounds/1/votes", headers={"Authorization": token})
    assert list_votes.status_code == 200
    assert len(list_votes.json()) == 2


def test_websocket_stream_echo(client):
    client, token = client
    trial_id = _create_trial(client, token)
    with client.websocket_connect(f"/trials/{trial_id}/rounds/1/stream") as ws:
        ws.send_text("hello")
        message = ws.receive_json()
        # first message is broadcast from manager, then echo
        if message.get("event") != "ping":
            message = ws.receive_json()
        assert message["event"] == "ping"
        assert message["echo"] == "hello"


def test_round_errors_and_timeouts(client):
    client, token = client
    trial_id = _create_trial(client, token)
    # request missing round detail
    missing = client.get(f"/trials/{trial_id}/rounds/99", headers={"Authorization": token})
    assert missing.status_code == 404
    invalid_trial_rounds = client.get(
        f"/trials/{uuid.uuid4()}/rounds", headers={"Authorization": token}
    )
    assert invalid_trial_rounds.status_code == 404
    # trigger timeout handling
    timeout_resp = client.post(
        f"/trials/{trial_id}/rounds/1/ask",
        json={"prompt": "Q1", "duration_seconds": 200},
        headers={"Authorization": token},
    )
    assert timeout_resp.status_code == 504
    missing_round_ask = client.post(
        f"/trials/{trial_id}/rounds/99/ask",
        json={"prompt": "Q1"},
        headers={"Authorization": token},
    )
    assert missing_round_ask.status_code == 404


def test_vote_routes_errors(client):
    client, token = client
    trial_id = _create_trial(client, token)
    invalid_trial = client.post(
        f"/trials/{uuid.uuid4()}/rounds/1/votes/collect",
        json=[],
        headers={"Authorization": token},
    )
    assert invalid_trial.status_code == 404
    invalid_vote = client.post(
        f"/trials/{trial_id}/rounds/1/votes/collect",
        json=[{"juror_model": "j1", "label": "unknown", "justification": "bad"}],
        headers={"Authorization": token},
    )
    assert invalid_vote.status_code == 400
    missing_round = client.get(
        f"/trials/{trial_id}/rounds/9/votes", headers={"Authorization": token}
    )
    assert missing_round.status_code == 404
