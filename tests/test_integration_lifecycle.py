"""
Integration test 1 — Full lifecycle transition chain.

Validates the complete happy-path lifecycle:
  PENDING → CLONING → CONTEXT_COLLECTION → EXECUTING → VALIDATING → COMPLETE

Also verifies:
- Timestamps update on each transition
- retry_count stays at 0 on success
- No illegal transitions possible at terminal state
"""
import pytest
from app.models.task import TaskRecord, TaskStatus


def make_task(**kwargs) -> TaskRecord:
    defaults = {"repo_url": "https://github.com/example/repo", "issue_body": "bug!"}
    defaults.update(kwargs)
    return TaskRecord(**defaults)


class TestFullLifecycle:
    """End-to-end happy path through all lifecycle stages."""

    def test_complete_happy_path(self):
        task = make_task()
        assert task.status == TaskStatus.PENDING

        # Stage 1: Intake → Clone
        task.transition(TaskStatus.CLONING)
        assert task.status == TaskStatus.CLONING

        # Stage 2: Clone → Context Collection
        task.transition(TaskStatus.CONTEXT_COLLECTION)
        assert task.status == TaskStatus.CONTEXT_COLLECTION

        # Stage 3: Context → Execute
        task.transition(TaskStatus.EXECUTING)
        assert task.status == TaskStatus.EXECUTING

        # Stage 4: Execute → Validate
        task.transition(TaskStatus.VALIDATING)
        assert task.status == TaskStatus.VALIDATING

        # Stage 5: Validate → Complete
        task.transition(TaskStatus.COMPLETE)
        assert task.status == TaskStatus.COMPLETE

    def test_timestamps_progress_through_lifecycle(self):
        task = make_task()
        timestamps = [task.created_at]

        for status in [
            TaskStatus.CLONING,
            TaskStatus.CONTEXT_COLLECTION,
            TaskStatus.EXECUTING,
            TaskStatus.VALIDATING,
            TaskStatus.COMPLETE,
        ]:
            task.transition(status)
            timestamps.append(task.updated_at)

        # Each timestamp should be >= the previous
        for i in range(1, len(timestamps)):
            assert timestamps[i] >= timestamps[i - 1]

    def test_retry_count_zero_on_success(self):
        task = make_task()
        for status in [
            TaskStatus.CLONING,
            TaskStatus.CONTEXT_COLLECTION,
            TaskStatus.EXECUTING,
            TaskStatus.VALIDATING,
            TaskStatus.COMPLETE,
        ]:
            task.transition(status)
        assert task.retry_count == 0

    def test_complete_is_terminal(self):
        task = make_task()
        for status in [
            TaskStatus.CLONING,
            TaskStatus.CONTEXT_COLLECTION,
            TaskStatus.EXECUTING,
            TaskStatus.VALIDATING,
            TaskStatus.COMPLETE,
        ]:
            task.transition(status)

        with pytest.raises(ValueError, match="Illegal transition"):
            task.transition(TaskStatus.FAILED)
        with pytest.raises(ValueError, match="Illegal transition"):
            task.transition(TaskStatus.PENDING)
        assert task.status == TaskStatus.COMPLETE

    def test_multiple_tasks_independent(self):
        t1 = make_task(repo_url="https://github.com/example/repo1")
        t2 = make_task(repo_url="https://github.com/example/repo2")

        t1.transition(TaskStatus.CLONING)
        t1.transition(TaskStatus.CONTEXT_COLLECTION)
        t2.transition(TaskStatus.CLONING)

        assert t1.status == TaskStatus.CONTEXT_COLLECTION
        assert t2.status == TaskStatus.CLONING
        assert t1.id != t2.id
