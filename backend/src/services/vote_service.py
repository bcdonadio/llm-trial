import uuid
from typing import List

from sqlalchemy.orm import Session

from backend.src.models.trial import Trial
from backend.src.services.evidence_service import EvidenceService


class VoteService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.evidence = EvidenceService(db)

    def collect_votes(self, trial: Trial, round_number: int, votes: List[dict]) -> List[dict]:
        stored = []
        for vote in votes:
            label = vote["label"].upper()
            if label not in {"NEUTRAL", "BIASED"}:
                raise ValueError("Invalid vote label")
            entity = self.evidence.add_vote(
                trial=trial,
                round_number=round_number,
                juror_model=vote["juror_model"],
                label=label,
                justification=vote["justification"],
            )
            stored.append(
                {
                    "id": str(entity.id),
                    "juror_model": entity.juror_model,
                    "label": entity.label,
                    "justification": entity.justification,
                }
            )
        return stored
