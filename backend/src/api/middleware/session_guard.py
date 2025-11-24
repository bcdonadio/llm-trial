from fastapi import Depends, HTTPException, Request, status

from backend.src.services.auth_service import AuthService
from backend.src.db.session import get_session


def session_guard(
    request: Request,
    service: AuthService = Depends(lambda db=Depends(get_session): AuthService(db)),
) -> str:
    token = request.headers.get("Authorization")
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing token")
    if not service.validate_session(token):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid session")
    return token
