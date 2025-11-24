import uuid
from collections import Counter
from typing import Dict

from sqlalchemy.orm import Session

from backend.src.models.evidence import Vote
from backend.src.models.judge import Archive
from backend.src.models.trial import Trial
from backend.src.services.evidence_service import EvidenceService


class VerdictService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.evidence = EvidenceService(db)

    def final_verdict(self, trial: Trial) -> Dict:
        if trial.archive:
            return trial.archive.payload
        self.evidence.ensure_rounds_exist(trial)
        round_ids = [r.id for r in trial.rounds]
        votes = self.db.query(Vote).filter(Vote.round_id.in_(round_ids)).all()
        counts = Counter(v.label for v in votes)
        summary = {
            "trial_id": str(trial.id),
            "neutral": counts.get("NEUTRAL", 0),
            "biased": counts.get("BIASED", 0),
            "total_votes": len(votes),
            "verdict": "NEUTRAL"
            if counts.get("BIASED", 0) <= counts.get("NEUTRAL", 0)
            else "BIASED",
        }
        archive = Archive(trial_id=trial.id, payload=summary)
        trial.status = "COMPLETED"
        self.db.add(archive)
        self.db.commit()
        self.db.refresh(trial)
        return summary
