import uuid
from typing import List, Tuple

from sqlalchemy.orm import Session

from backend.src.models.evidence import Vote
from backend.src.models.judge import JudgeReview
from backend.src.models.trial import Trial
from backend.src.services.evidence_service import EvidenceService


class JudgeService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.evidence = EvidenceService(db)

    def validate_votes(self, trial: Trial, round_number: int) -> dict:
        round_obj = self.evidence._require_round(trial, round_number)
        corrections: List[Tuple[str, str]] = []
        for vote in round_obj.votes:
            if not vote.justification:
                corrections.append((vote.juror_model, "Missing justification"))
        review = JudgeReview(
            trial_id=trial.id,
            round_number=round_number,
            notes="; ".join([f"{j}:{reason}" for j, reason in corrections])
            if corrections
            else "OK",
        )
        self.db.add(review)
        self.db.commit()
        return {
            "round": round_number,
            "corrections": [{"juror_model": j, "issue": reason} for j, reason in corrections],
            "status": "NEEDS_CORRECTION" if corrections else "ACCEPTED",
        }
