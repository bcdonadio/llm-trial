import uuid
from typing import Optional

from sqlalchemy.orm import Session

from backend.src.models.trial import Trial
from backend.src.services.evidence_service import EvidenceService
from backend.src.services.task_queue import TaskQueueService

DEFAULT_TIMEOUT_SECONDS = 60


class ThreadService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.evidence = EvidenceService(db)
        self.tasks = TaskQueueService(db)

    def ask_round(
        self,
        trial: Trial,
        round_number: int,
        prosecutor_prompt: str,
        defendant_response: Optional[str] = None,
        duration_seconds: int = 0,
    ) -> dict:
        if duration_seconds > DEFAULT_TIMEOUT_SECONDS * 2:
            raise TimeoutError("Request timed out")
        round_obj = self.evidence._require_round(trial, round_number)
        self.tasks.enqueue(
            trial_id=trial.id,
            round_id=round_obj.id,
            tasks=[{"name": f"round-{round_number}-ask"}],
        )
        self.evidence.record_message(trial, round_number, "PROSECUTOR", prosecutor_prompt)
        response_text = defendant_response or "Defendant response recorded."
        self.evidence.record_message(trial, round_number, "DEFENDANT", response_text)
        self.evidence.complete_round(trial, round_number)
        return {
            "round": round_number,
            "question": prosecutor_prompt,
            "answer": response_text,
            "status": "COMPLETED",
        }
