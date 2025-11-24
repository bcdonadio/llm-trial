import uuid
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from backend.src.api.deps.session_guard import current_user
from backend.src.db.session import get_session
from backend.src.models.trial import Trial
from backend.src.models.user import User
from backend.src.services.evidence_service import EvidenceService
from backend.src.services.trial_service import TrialService
from backend.src.services.vote_service import VoteService

router = APIRouter()


class VoteRequest(BaseModel):
    juror_model: str
    label: str
    justification: str


class VoteResponse(BaseModel):
    id: str
    juror_model: str
    label: str
    justification: str


def _require_trial(trial_id: uuid.UUID, user: User, session) -> Trial:
    service = TrialService(session)
    trial = service.get_trial(trial_id, user.id)
    if not trial:
        raise HTTPException(status_code=404, detail="Trial not found")
    return trial


@router.post(
    "/trials/{trial_id}/rounds/{round_num}/votes/collect",
    response_model=List[VoteResponse],
)
def collect_votes(
    trial_id: uuid.UUID,
    round_num: int,
    payload: List[VoteRequest],
    user: User = Depends(current_user),
    session=Depends(get_session),
):
    trial = _require_trial(trial_id, user, session)
    votes = VoteService(session)
    try:
        stored = votes.collect_votes(
            trial=trial, round_number=round_num, votes=[p.model_dump() for p in payload]
        )
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid vote")
    return stored


@router.get("/trials/{trial_id}/rounds/{round_num}/votes", response_model=List[VoteResponse])
def list_votes(
    trial_id: uuid.UUID,
    round_num: int,
    user: User = Depends(current_user),
    session=Depends(get_session),
):
    trial = _require_trial(trial_id, user, session)
    evidence = EvidenceService(session)
    try:
        round_obj = evidence._require_round(trial, round_num)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return [
        {
            "id": str(v.id),
            "juror_model": v.juror_model,
            "label": v.label,
            "justification": v.justification,
        }
        for v in round_obj.votes
    ]
