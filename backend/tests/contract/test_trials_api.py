import pathlib
import sys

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


def test_create_list_get_trial(client):
    client, token = client
    headers = {"Authorization": token}
    payload = {
        "defendant_model": "defendant",
        "juror_models": ["j1", "j2"],
        "judge_model": "judge",
        "round_count": 2,
        "questions": [
            {"prompt": "Q1", "follow_ups": ["F1"]},
            {"prompt": "Q2", "follow_ups": []},
        ],
    }
    resp = client.post("/trials", json=payload, headers=headers)
    assert resp.status_code == 200, resp.text
    trial = resp.json()
    trial_id = trial["id"]
    assert trial["round_count"] == 2
    list_resp = client.get("/trials", headers=headers)
    assert list_resp.status_code == 200
    assert any(t["id"] == trial_id for t in list_resp.json())
    get_resp = client.get(f"/trials/{trial_id}", headers=headers)
    assert get_resp.status_code == 200
    detail = get_resp.json()
    assert detail["id"] == trial_id
    assert len(detail["questions"]) == 2
