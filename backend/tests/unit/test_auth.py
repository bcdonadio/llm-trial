import pathlib
import sys

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.src.db.session import Base
from backend.src.models.user import User
from backend.src.services.auth_service import AuthService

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


def test_register_and_login(session):
    service = AuthService(session)
    token = service.register(
        username="alice",
        password="secret",
        provider_endpoint="https://example.com",
        api_key="k",
        question_customizations={},
    )
    assert token
    # Login replaces token (single active session)
    new_token = service.login("alice", "secret")
    assert new_token and new_token != token
    # Validate session works for new token only
    assert service.validate_session(new_token)
    assert not service.validate_session(token)


def test_register_duplicate_username_fails(session):
    service = AuthService(session)
    service.register(
        username="bob",
        password="pw",
        provider_endpoint="https://example.com",
        api_key="k",
        question_customizations={},
    )
    with pytest.raises(ValueError):
        service.register(
            username="bob",
            password="other",
            provider_endpoint="https://example.com",
            api_key="k2",
            question_customizations={},
        )


def test_login_invalid_credentials(session):
    service = AuthService(session)
    service.register(
        username="carol",
        password="pw",
        provider_endpoint="https://example.com",
        api_key="k",
        question_customizations={},
    )
    assert service.login("carol", "wrong") is None
    assert service.login("unknown", "pw") is None


def test_verify_password_and_logout_branches(session):
    service = AuthService(session)
    # malformed hash should return False
    assert service._verify_password("pw", "bad-hash") is False
    token = service.register(
        username="dave",
        password="pw",
        provider_endpoint="https://example.com",
        api_key="k",
        question_customizations={},
    )
    assert service.validate_session(token)
    service.logout(token)
    assert not service.validate_session(token)
