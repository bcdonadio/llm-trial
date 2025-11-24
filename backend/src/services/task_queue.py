import datetime as dt
import uuid
from typing import Iterable, List, Optional

from sqlalchemy.orm import Session

from backend.src.models.evidence import Task

VALID_STATES = {"QUEUED", "PROCESSING", "COMPLETED", "FAILED", "ABORTED"}


class TaskQueueService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def enqueue(
        self,
        trial_id: uuid.UUID,
        tasks: Iterable[dict],
        round_id: Optional[uuid.UUID] = None,
    ) -> List[Task]:
        created: List[Task] = []
        for index, item in enumerate(tasks, start=1):
            task = Task(
                trial_id=trial_id,
                round_id=round_id,
                name=item["name"],
                order=item.get("order", index),
            )
            self.db.add(task)
            created.append(task)
        self.db.commit()
        return created

    def list_tasks(self, trial_id: uuid.UUID) -> List[Task]:
        return (
            self.db.query(Task).filter(Task.trial_id == trial_id).order_by(Task.order.asc()).all()
        )

    def transition(self, task_id: uuid.UUID, target_state: str, request_count: int = 0) -> Task:
        if target_state not in VALID_STATES:
            raise ValueError("Invalid state transition")
        task = self._require_task(task_id)
        now = dt.datetime.utcnow()
        if target_state == "PROCESSING":
            task.started_at = now
        if target_state in {"COMPLETED", "FAILED", "ABORTED"}:
            task.completed_at = now
            if task.started_at:
                task.duration_ms = int((now - task.started_at).total_seconds() * 1000)
        task.state = target_state
        task.request_count = request_count or task.request_count
        self.db.commit()
        self.db.refresh(task)
        return task

    def record_error(self, task_id: uuid.UUID, error_code: str, request_count: int) -> Task:
        task = self.transition(task_id, "FAILED", request_count=request_count)
        task.error_code = error_code
        self.db.commit()
        self.db.refresh(task)
        return task

    def _require_task(self, task_id: uuid.UUID) -> Task:
        task = self.db.query(Task).filter(Task.id == task_id).one_or_none()
        if not task:
            raise ValueError("Task not found")
        return task
