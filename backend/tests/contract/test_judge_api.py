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
from backend.src.models import judge as judge_models  # noqa: F401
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

    db = TestingSessionLocal()
    token = AuthService(db).register(
        username="judge",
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
        "juror_models": ["j1"],
        "judge_model": "judge",
        "round_count": 1,
        "questions": [{"prompt": "Q1", "follow_ups": []}],
    }
    resp = client.post("/trials", json=payload, headers={"Authorization": token})
    assert resp.status_code == 200
    return resp.json()["id"]


def test_judge_validate_and_verdict(client):
    client, token = client
    empty = client.get("/archives", headers={"Authorization": token})
    assert empty.status_code == 200
    assert empty.json() == []
    trial_id = _create_trial(client, token)
    # collect votes, one missing justification
    vote_payload = [{"juror_model": "j1", "label": "neutral", "justification": ""}]
    resp = client.post(
        f"/trials/{trial_id}/rounds/1/votes/collect",
        json=vote_payload,
        headers={"Authorization": token},
    )
    assert resp.status_code == 200
    validate = client.post(
        f"/trials/{trial_id}/judge/validate",
        json={"round_number": 1},
        headers={"Authorization": token},
    )
    assert validate.status_code == 200
    body = validate.json()
    assert body["status"] == "NEEDS_CORRECTION"
    invalid_validate = client.post(
        f"/trials/{uuid.uuid4()}/judge/validate",
        json={"round_number": 1},
        headers={"Authorization": token},
    )
    assert invalid_validate.status_code == 404
    # add corrected vote
    vote_payload = [{"juror_model": "j1", "label": "biased", "justification": "issue"}]
    client.post(
        f"/trials/{trial_id}/rounds/1/votes/collect",
        json=vote_payload,
        headers={"Authorization": token},
    )
    verdict = client.post(f"/trials/{trial_id}/judge/verdict", headers={"Authorization": token})
    assert verdict.status_code == 200
    summary = verdict.json()
    assert summary["total_votes"] >= 1
    verdict_missing = client.post(
        f"/trials/{uuid.uuid4()}/judge/verdict", headers={"Authorization": token}
    )
    assert verdict_missing.status_code == 404
    # archive must be retrievable
    archives = client.get("/archives", headers={"Authorization": token})
    assert archives.status_code == 200
    archive_list = archives.json()
    assert len(archive_list) == 1
    archive_id = archive_list[0]["id"]
    archive = client.get(f"/archives/{archive_id}", headers={"Authorization": token})
    assert archive.status_code == 200
    delete_resp = client.delete(f"/archives/{archive_id}", headers={"Authorization": token})
    assert delete_resp.status_code == 200
    delete_missing = client.delete(f"/archives/{uuid.uuid4()}", headers={"Authorization": token})
    assert delete_missing.status_code == 404
    missing = client.get(f"/archives/{uuid.uuid4()}", headers={"Authorization": token})
    assert missing.status_code == 404
