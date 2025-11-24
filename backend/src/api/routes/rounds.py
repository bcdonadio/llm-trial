import uuid
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from backend.src.api.deps.session_guard import current_user
from backend.src.db.session import get_session
from backend.src.models.evidence import Round
from backend.src.models.trial import Trial
from backend.src.models.user import User
from backend.src.services.evidence_service import EvidenceService
from backend.src.services.thread_service import ThreadService
from backend.src.services.trial_service import TrialService

router = APIRouter()


class RoundSummary(BaseModel):
    number: int
    status: str
    question_prompt: str


class MessagePayload(BaseModel):
    role: str
    content: str


class VotePayload(BaseModel):
    juror_model: str
    label: str
    justification: str


class RoundDetail(BaseModel):
    number: int
    status: str
    question_prompt: str
    messages: List[MessagePayload]
    votes: List[VotePayload]


class AskRequest(BaseModel):
    prompt: str
    defendant_response: str | None = None
    duration_seconds: int | None = None


def _serialize_round(round_obj: Round) -> dict:
    return {
        "number": round_obj.number,
        "status": round_obj.status,
        "question_prompt": round_obj.question_prompt,
    }


def _serialize_round_detail(round_obj: Round) -> dict:
    return {
        "number": round_obj.number,
        "status": round_obj.status,
        "question_prompt": round_obj.question_prompt,
        "messages": [
            {"role": m.role, "content": m.content}
            for m in sorted(round_obj.messages, key=lambda m: m.sequence)
        ],
        "votes": [
            {
                "juror_model": v.juror_model,
                "label": v.label,
                "justification": v.justification,
            }
            for v in round_obj.votes
        ],
    }


def _require_trial(trial_id: uuid.UUID, user: User, session) -> Trial:
    service = TrialService(session)
    trial = service.get_trial(trial_id, user.id)
    if not trial:
        raise HTTPException(status_code=404, detail="Trial not found")
    return trial


@router.get("/trials/{trial_id}/rounds", response_model=List[RoundSummary])
def list_rounds(
    trial_id: uuid.UUID, user: User = Depends(current_user), session=Depends(get_session)
):
    trial = _require_trial(trial_id, user, session)
    evidence = EvidenceService(session)
    evidence.ensure_rounds_exist(trial)
    rounds = evidence.list_rounds(trial)
    return [_serialize_round(r) for r in rounds]


@router.get("/trials/{trial_id}/rounds/{round_num}", response_model=RoundDetail)
def get_round_detail(
    trial_id: uuid.UUID,
    round_num: int,
    user: User = Depends(current_user),
    session=Depends(get_session),
):
    trial = _require_trial(trial_id, user, session)
    evidence = EvidenceService(session)
    evidence.ensure_rounds_exist(trial)
    try:
        round_obj = evidence._require_round(trial, round_num)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return _serialize_round_detail(round_obj)


@router.post("/trials/{trial_id}/rounds/{round_num}/ask", response_model=dict)
def ask_round(
    trial_id: uuid.UUID,
    round_num: int,
    payload: AskRequest,
    user: User = Depends(current_user),
    session=Depends(get_session),
):
    trial = _require_trial(trial_id, user, session)
    evidence = EvidenceService(session)
    evidence.ensure_rounds_exist(trial)
    thread = ThreadService(session)
    try:
        result = thread.ask_round(
            trial=trial,
            round_number=round_num,
            prosecutor_prompt=payload.prompt,
            defendant_response=payload.defendant_response,
            duration_seconds=payload.duration_seconds or 0,
        )
    except TimeoutError:
        raise HTTPException(status_code=504, detail="Round timed out")
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return result
