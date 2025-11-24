import uuid
from typing import List

from sqlalchemy.orm import Session

from backend.src.models.evidence import Message, Round, Vote
from backend.src.models.trial import Trial


class EvidenceService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def ensure_rounds_exist(self, trial: Trial) -> List[Round]:
        if trial.rounds:
            return trial.rounds
        rounds: List[Round] = []
        for idx in range(1, trial.round_count + 1):
            prompt = self._prompt_for_round(trial, idx)
            rounds.append(
                Round(trial_id=trial.id, number=idx, question_prompt=prompt, status="PENDING")
            )
        self.db.add_all(rounds)
        self.db.commit()
        self.db.refresh(trial)
        return rounds

    def record_message(self, trial: Trial, round_number: int, role: str, content: str) -> Message:
        round_obj = self._require_round(trial, round_number)
        sequence = len(round_obj.messages) + 1
        message = Message(round_id=round_obj.id, sequence=sequence, role=role, content=content)
        self.db.add(message)
        round_obj.status = "RUNNING"
        self.db.commit()
        self.db.refresh(round_obj)
        return message

    def complete_round(self, trial: Trial, round_number: int) -> Round:
        round_obj = self._require_round(trial, round_number)
        round_obj.status = "COMPLETED"
        self.db.commit()
        self.db.refresh(round_obj)
        return round_obj

    def list_rounds(self, trial: Trial) -> List[Round]:
        return (
            self.db.query(Round)
            .filter(Round.trial_id == trial.id)
            .order_by(Round.number.asc())
            .all()
        )

    def add_vote(
        self, trial: Trial, round_number: int, juror_model: str, label: str, justification: str
    ) -> Vote:
        round_obj = self._require_round(trial, round_number)
        vote = Vote(
            round_id=round_obj.id,
            juror_model=juror_model,
            label=label,
            justification=justification,
        )
        self.db.add(vote)
        self.db.commit()
        self.db.refresh(vote)
        return vote

    def _require_round(self, trial: Trial, round_number: int) -> Round:
        existing = (
            self.db.query(Round)
            .filter(Round.trial_id == trial.id, Round.number == round_number)
            .one_or_none()
        )
        if not existing:
            self.ensure_rounds_exist(trial)
            existing = (
                self.db.query(Round)
                .filter(Round.trial_id == trial.id, Round.number == round_number)
                .one_or_none()
            )
        if not existing:
            raise ValueError("Round not found")
        return existing

    def _prompt_for_round(self, trial: Trial, index: int) -> str:
        questions = sorted(trial.question_set.questions, key=lambda q: q.order)
        if index <= len(questions):
            return questions[index - 1].prompt
        return "Unspecified prompt"
