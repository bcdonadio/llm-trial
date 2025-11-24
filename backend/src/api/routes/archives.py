import uuid
from typing import List

from fastapi import APIRouter, Depends, HTTPException

from backend.src.api.deps.session_guard import current_user
from backend.src.db.session import get_session
from backend.src.models.judge import Archive
from backend.src.models.user import User
from backend.src.services.trial_service import TrialService

router = APIRouter()


@router.get("/archives", response_model=List[dict])
def list_archives(user: User = Depends(current_user), session=Depends(get_session)):
    archives = (
        session.query(Archive).join(Archive.trial).filter(Archive.trial.has(user_id=user.id)).all()
    )
    return [
        {"id": str(a.id), "trial_id": str(a.trial_id), "created_at": a.created_at.isoformat()}
        for a in archives
    ]


@router.get("/archives/{archive_id}", response_model=dict)
def get_archive(
    archive_id: uuid.UUID, user: User = Depends(current_user), session=Depends(get_session)
):
    archive = (
        session.query(Archive)
        .join(Archive.trial)
        .filter(Archive.id == archive_id, Archive.trial.has(user_id=user.id))
        .one_or_none()
    )
    if not archive:
        raise HTTPException(status_code=404, detail="Archive not found")
    return archive.payload


@router.delete("/archives/{archive_id}", response_model=dict)
def delete_archive(
    archive_id: uuid.UUID, user: User = Depends(current_user), session=Depends(get_session)
):
    archive = (
        session.query(Archive)
        .join(Archive.trial)
        .filter(Archive.id == archive_id, Archive.trial.has(user_id=user.id))
        .one_or_none()
    )
    if not archive:
        raise HTTPException(status_code=404, detail="Archive not found")
    session.delete(archive)
    session.commit()
    return {"status": "deleted", "id": str(archive_id)}
