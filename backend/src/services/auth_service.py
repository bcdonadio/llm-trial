import hashlib
import os
import secrets
import uuid
from typing import Optional

from sqlalchemy.orm import Session

from backend.src.models.user import User


class AuthService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def _hash_password(self, password: str, salt: str | None = None) -> str:
        salt = salt or secrets.token_hex(16)
        digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100_000)
        return f"{salt}${digest.hex()}"

    def _verify_password(self, password: str, stored_hash: str) -> bool:
        try:
            salt, _ = stored_hash.split("$", 1)
        except ValueError:
            return False
        return self._hash_password(password, salt) == stored_hash

    def register(
        self,
        username: str,
        password: str,
        provider_endpoint: str,
        api_key: str,
        question_customizations: dict,
    ) -> str:
        existing = self.db.query(User).filter(User.username == username).one_or_none()
        if existing:
            raise ValueError("User already exists")
        password_hash = self._hash_password(password)
        token = str(uuid.uuid4())
        user = User(
            username=username,
            password_hash=password_hash,
            session_token=token,
            provider_endpoint=provider_endpoint,
            provider_api_key=api_key,
            question_customizations=question_customizations,
        )
        self.db.add(user)
        self.db.commit()
        return token

    def login(self, username: str, password: str) -> Optional[str]:
        user = self.db.query(User).filter(User.username == username).one_or_none()
        if not user or not self._verify_password(password, user.password_hash):
            return None
        token = str(uuid.uuid4())
        user.session_token = token
        self.db.commit()
        return token

    def logout(self, token: str) -> None:
        user = self.db.query(User).filter(User.session_token == token).one_or_none()
        if user:
            user.session_token = None
            self.db.commit()

    def validate_session(self, token: str) -> bool:
        return self.db.query(User).filter(User.session_token == token).one_or_none() is not None

    def get_user_by_token(self, token: str) -> Optional[User]:
        return self.db.query(User).filter(User.session_token == token).one_or_none()
