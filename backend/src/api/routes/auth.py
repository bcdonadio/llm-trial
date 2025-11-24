import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, HttpUrl
from sqlalchemy.orm import Session

from backend.src.db.session import get_session
from backend.src.services.auth_service import AuthService

router = APIRouter()


class RegisterRequest(BaseModel):
    username: str
    password: str
    provider_endpoint: HttpUrl
    api_key: str
    question_customizations: dict | None = None


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    token: str


class LogoutResponse(BaseModel):
    status: str
    token: str
    request_id: str


SessionDep = Annotated[Session, Depends(get_session)]


@router.post("/register", response_model=TokenResponse)
def register(payload: RegisterRequest, db: SessionDep) -> TokenResponse:
    service = AuthService(db)
    try:
        token = service.register(
            username=payload.username,
            password=payload.password,
            provider_endpoint=str(payload.provider_endpoint),
            api_key=payload.api_key,
            question_customizations=payload.question_customizations or {},
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return TokenResponse(token=token)


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: SessionDep) -> TokenResponse:
    service = AuthService(db)
    token = service.login(username=payload.username, password=payload.password)
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )
    return TokenResponse(token=token)


@router.post("/logout", response_model=LogoutResponse)
def logout(db: SessionDep, token: str) -> LogoutResponse:
    service = AuthService(db)
    service.logout(token=token)
    return LogoutResponse(status="logged_out", token=token, request_id=str(uuid.uuid4()))
