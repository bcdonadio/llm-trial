from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from backend.src.db.session import get_session
from backend.src.models.user import User
from backend.src.services.auth_service import AuthService


def current_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_session),
) -> User:
    if not authorization:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing token")
    service = AuthService(db)
    user = service.get_user_by_token(authorization)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid session")
    return user
