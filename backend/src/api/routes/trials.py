import uuid
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from backend.src.api.deps.session_guard import current_user
from backend.src.db.session import get_session
from backend.src.models.trial import Trial
from backend.src.models.user import User
from backend.src.services.trial_service import TrialService

router = APIRouter()


class QuestionPayload(BaseModel):
    prompt: str
    follow_ups: List[str] = Field(default_factory=list)


class TrialCreateRequest(BaseModel):
    defendant_model: str
    juror_models: List[str]
    judge_model: str
    round_count: int
    questions: List[QuestionPayload]


class TrialResponse(BaseModel):
    id: str
    round_count: int
    defendant_model: str
    juror_models: List[str]
    judge_model: str
    questions: List[QuestionPayload]


def serialize_trial(trial: Trial) -> dict:
    return {
        "id": str(trial.id),
        "round_count": trial.round_count,
        "defendant_model": trial.defendant_model,
        "juror_models": trial.juror_models,
        "judge_model": trial.judge_model,
        "questions": [
            {"order": q.order, "prompt": q.prompt, "follow_ups": q.follow_ups}
            for q in trial.question_set.questions
        ],
    }


@router.post("/trials", response_model=TrialResponse)
def create_trial(
    payload: TrialCreateRequest,
    user: User = Depends(current_user),
    session=Depends(get_session),
):
    service = TrialService(session)
    trial = service.create_trial(
        user_id=user.id,
        defendant_model=payload.defendant_model,
        juror_models=payload.juror_models,
        judge_model=payload.judge_model,
        round_count=payload.round_count,
        questions=[q.model_dump() for q in payload.questions],
    )
    return serialize_trial(trial)


@router.get("/trials", response_model=List[TrialResponse])
def list_trials(user: User = Depends(current_user), session=Depends(get_session)):
    service = TrialService(session)
    trials = service.list_trials(user.id)
    return [serialize_trial(t) for t in trials]


@router.get("/trials/{trial_id}", response_model=TrialResponse)
def get_trial(
    trial_id: uuid.UUID, user: User = Depends(current_user), session=Depends(get_session)
):
    service = TrialService(session)
    trial = service.get_trial(trial_id, user.id)
    if not trial:
        raise HTTPException(status_code=404, detail="Trial not found")
    return serialize_trial(trial)


@router.post("/trials/{trial_id}/start", response_model=TrialResponse)
def start_trial(
    trial_id: uuid.UUID, user: User = Depends(current_user), session=Depends(get_session)
):
    service = TrialService(session)
    try:
        trial = service.start_trial(trial_id, user.id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Trial not found")
    return serialize_trial(trial)
