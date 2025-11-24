import uuid
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from backend.src.api.deps.session_guard import current_user
from backend.src.db.session import get_session
from backend.src.models.user import User
from backend.src.services.trial_service import TrialService

router = APIRouter()


class QuestionPayload(BaseModel):
    prompt: str
    follow_ups: List[str] = Field(default_factory=list)


def serialize_questions(trial):
    return [
        {"order": q.order, "prompt": q.prompt, "follow_ups": q.follow_ups}
        for q in trial.question_set.questions
    ]


@router.get("/trials/{trial_id}/questions", response_model=List[QuestionPayload])
def get_questions(
    trial_id: uuid.UUID, user: User = Depends(current_user), session=Depends(get_session)
):
    service = TrialService(session)
    trial = service.get_trial(trial_id, user.id)
    if not trial:
        raise HTTPException(status_code=404, detail="Trial not found")
    return serialize_questions(trial)


@router.put("/trials/{trial_id}/questions", response_model=List[QuestionPayload])
def replace_questions(
    trial_id: uuid.UUID,
    payload: List[QuestionPayload],
    user: User = Depends(current_user),
    session=Depends(get_session),
):
    service = TrialService(session)
    try:
        trial = service.replace_questions(trial_id, user.id, [q.model_dump() for q in payload])
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return serialize_questions(trial)


@router.post("/trials/{trial_id}/questions", response_model=List[QuestionPayload])
def add_question(
    trial_id: uuid.UUID,
    payload: QuestionPayload,
    user: User = Depends(current_user),
    session=Depends(get_session),
):
    service = TrialService(session)
    try:
        trial = service.add_question(trial_id, user.id, payload.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return serialize_questions(trial)


@router.patch("/trials/{trial_id}/questions/{order}", response_model=List[QuestionPayload])
def update_question(
    trial_id: uuid.UUID,
    order: int,
    payload: QuestionPayload,
    user: User = Depends(current_user),
    session=Depends(get_session),
):
    service = TrialService(session)
    try:
        trial = service.update_question(trial_id, user.id, order, payload.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return serialize_questions(trial)
