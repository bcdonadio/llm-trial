import pathlib
import sys
import uuid

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.src.db.session import Base
from backend.src.models import evidence as evidence_models  # noqa: F401
from backend.src.services.task_queue import TaskQueueService

ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_task_lifecycle():
    engine = create_engine("sqlite:///:memory:", future=True)
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    Base.metadata.create_all(engine)
    db = TestingSessionLocal()
    try:
        service = TaskQueueService(db)
        trial_id = uuid.uuid4()
        tasks = service.enqueue(trial_id=trial_id, round_id=None, tasks=[{"name": "t1"}])
        assert len(tasks) == 1
        task = tasks[0]
        listed = service.list_tasks(trial_id)
        assert listed[0].state == "QUEUED"

        processing = service.transition(task.id, "PROCESSING", request_count=1)
        assert processing.state == "PROCESSING"
        done = service.transition(task.id, "COMPLETED", request_count=2)
        assert done.state == "COMPLETED"
        assert done.request_count == 2
        assert done.duration_ms is not None
        # record error path
        errored = service.record_error(task.id, "TIMEOUT", request_count=3)
        assert errored.error_code == "TIMEOUT"
        with pytest.raises(ValueError):
            service.transition(task.id, "UNKNOWN")
        # transition without prior processing and missing task handling
        task2 = service.enqueue(trial_id=trial_id, round_id=None, tasks=[{"name": "t2"}])[0]
        failed = service.transition(task2.id, "FAILED")
        assert failed.state == "FAILED"
        with pytest.raises(ValueError):
            service.transition(uuid.uuid4(), "COMPLETED")
    finally:
        db.close()
