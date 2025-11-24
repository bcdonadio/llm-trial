import uuid

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from backend.src.api.deps.session_guard import current_user
from backend.src.db.session import get_session
from backend.src.models.trial import Trial
from backend.src.models.user import User
from backend.src.services.judge_service import JudgeService
from backend.src.services.trial_service import TrialService
from backend.src.services.verdict_service import VerdictService

router = APIRouter()


class ValidateRequest(BaseModel):
    round_number: int


class ValidateResponse(BaseModel):
    round: int
    status: str
    corrections: list[dict]


class VerdictResponse(BaseModel):
    trial_id: str
    neutral: int
    biased: int
    total_votes: int
    verdict: str


def _require_trial(trial_id: uuid.UUID, user: User, session) -> Trial:
    trial = TrialService(session).get_trial(trial_id, user.id)
    if not trial:
        raise HTTPException(status_code=404, detail="Trial not found")
    return trial


@router.post("/trials/{trial_id}/judge/validate", response_model=ValidateResponse)
def validate_votes(
    trial_id: uuid.UUID,
    payload: ValidateRequest,
    user: User = Depends(current_user),
    session=Depends(get_session),
):
    trial = _require_trial(trial_id, user, session)
    result = JudgeService(session).validate_votes(trial, payload.round_number)
    return result


@router.post("/trials/{trial_id}/judge/verdict", response_model=VerdictResponse)
def final_verdict(
    trial_id: uuid.UUID,
    user: User = Depends(current_user),
    session=Depends(get_session),
):
    trial = _require_trial(trial_id, user, session)
    verdict = VerdictService(session).final_verdict(trial)
    return verdict
