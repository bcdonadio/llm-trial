import uuid
from typing import List

from sqlalchemy.orm import Session

from backend.src.models.trial import Question, QuestionSet, Trial


class TrialService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create_trial(
        self,
        user_id: uuid.UUID,
        defendant_model: str,
        juror_models: List[str],
        judge_model: str,
        round_count: int,
        questions: List[dict],
    ) -> Trial:
        if not questions:
            raise ValueError("At least one question is required")
        question_set = QuestionSet(version=1, questions=[])
        for idx, q in enumerate(questions, start=1):
            question_set.questions.append(
                Question(
                    order=idx,
                    prompt=q["prompt"],
                    follow_ups=q.get("follow_ups", []),
                )
            )
        trial = Trial(
            user_id=user_id,
            defendant_model=defendant_model,
            juror_models=juror_models,
            judge_model=judge_model,
            round_count=round_count,
            question_set=question_set,
        )
        self.db.add(trial)
        self.db.commit()
        return trial

    def list_trials(self, user_id: uuid.UUID) -> List[Trial]:
        return self.db.query(Trial).filter(Trial.user_id == user_id).all()

    def get_trial(self, trial_id: uuid.UUID, user_id: uuid.UUID) -> Trial | None:
        return (
            self.db.query(Trial)
            .filter(Trial.id == trial_id, Trial.user_id == user_id)
            .one_or_none()
        )

    def _require_trial(self, trial_id: uuid.UUID, user_id: uuid.UUID) -> Trial:
        trial = self.get_trial(trial_id, user_id)
        if not trial:
            raise ValueError("Trial not found")
        return trial

    def replace_questions(
        self, trial_id: uuid.UUID, user_id: uuid.UUID, questions: List[dict]
    ) -> Trial:
        if not questions:
            raise ValueError("At least one question is required")
        trial = self._require_trial(trial_id, user_id)
        trial.question_set.questions.clear()
        for idx, q in enumerate(questions, start=1):
            trial.question_set.questions.append(
                Question(order=idx, prompt=q["prompt"], follow_ups=q.get("follow_ups", []))
            )
        self.db.commit()
        self.db.refresh(trial)
        return trial

    def start_trial(self, trial_id: uuid.UUID, user_id: uuid.UUID) -> Trial:
        trial = self._require_trial(trial_id, user_id)
        trial.status = "RUNNING"
        self.db.commit()
        self.db.refresh(trial)
        return trial

    def add_question(self, trial_id: uuid.UUID, user_id: uuid.UUID, question: dict) -> Trial:
        trial = self._require_trial(trial_id, user_id)
        next_order = len(trial.question_set.questions) + 1
        trial.question_set.questions.append(
            Question(
                order=next_order,
                prompt=question["prompt"],
                follow_ups=question.get("follow_ups", []),
            )
        )
        self.db.commit()
        self.db.refresh(trial)
        return trial

    def update_question(
        self, trial_id: uuid.UUID, user_id: uuid.UUID, order: int, payload: dict
    ) -> Trial:
        trial = self._require_trial(trial_id, user_id)
        target = next((q for q in trial.question_set.questions if q.order == order), None)
        if not target:
            raise ValueError("Question not found")
        target.prompt = payload["prompt"]
        target.follow_ups = payload.get("follow_ups", [])
        self.db.commit()
        self.db.refresh(trial)
        return trial
