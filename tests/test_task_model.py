"""
Smoke tests for TaskRecord state machine.
These run without a DB — pure model logic.
"""
import pytest
from app.models.task import TaskRecord, TaskStatus


def make_task(**kwargs) -> TaskRecord:
    defaults = {"repo_url": "https://github.com/example/repo", "issue_body": "bug!"}
    defaults.update(kwargs)
    return TaskRecord(**defaults)


def test_initial_status():
    task = make_task()
    assert task.status == TaskStatus.PENDING


def test_valid_transition_chain():
    task = make_task()
    for status in [
        TaskStatus.CLONING,
        TaskStatus.CONTEXT_COLLECTION,
        TaskStatus.EXECUTING,
        TaskStatus.VALIDATING,
        TaskStatus.COMPLETE,
    ]:
        task.transition(status)
        assert task.status == status


def test_invalid_transition_raises():
    task = make_task()
    with pytest.raises(ValueError, match="Illegal transition"):
        task.transition(TaskStatus.COMPLETE)  # can't jump from PENDING to COMPLETE


def test_terminal_state_blocks_transition():
    task = make_task()
    task.transition(TaskStatus.CLONING)
    task.transition(TaskStatus.CONTEXT_COLLECTION)
    task.transition(TaskStatus.EXECUTING)
    task.transition(TaskStatus.VALIDATING)
    task.transition(TaskStatus.COMPLETE)
    with pytest.raises(ValueError):
        task.transition(TaskStatus.FAILED)


def test_failed_can_retry():
    task = make_task()
    task.transition(TaskStatus.CLONING)
    task.transition(TaskStatus.FAILED)
    assert task.can_retry()
    task.increment_retry()
    assert task.retry_count == 1
    task.transition(TaskStatus.CLONING)  # retry re-enters at CLONING


def test_failed_escalates_when_retries_exhausted():
    task = make_task(max_retries=1)
    task.transition(TaskStatus.CLONING)
    task.transition(TaskStatus.FAILED)
    task.increment_retry()
    assert not task.can_retry()
    task.transition(TaskStatus.ESCALATED)
    assert task.status == TaskStatus.ESCALATED


def test_updated_at_changes_on_transition():
    task = make_task()
    before = task.updated_at
    task.transition(TaskStatus.CLONING)
    assert task.updated_at >= before
