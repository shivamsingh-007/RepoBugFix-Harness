"""
Integration test 2 — Retry and escalation flow.

Validates failure and retry behavior:
  PENDING → CLONING → FAILED → (retry) → CLONING → FAILED → (exhausted) → ESCALATED

Also verifies:
- can_retry() returns correct values
- increment_retry() increments correctly
- Max retries boundary
- Escalation at limit
- Recovery from FAILED back to CLONING
"""
import pytest
from app.models.task import TaskRecord, TaskStatus


def make_task(**kwargs) -> TaskRecord:
    defaults = {"repo_url": "https://github.com/example/repo", "issue_body": "bug!"}
    defaults.update(kwargs)
    return TaskRecord(**defaults)


class TestRetryFlow:
    """Failure → retry → escalation path."""

    def test_single_retry_success(self):
        """Fail once, retry, then succeed."""
        task = make_task(max_retries=3)
        task.transition(TaskStatus.CLONING)
        task.transition(TaskStatus.FAILED)

        assert task.can_retry()
        task.increment_retry()
        assert task.retry_count == 1

        # Retry re-enters at CLONING
        task.transition(TaskStatus.CLONING)
        task.transition(TaskStatus.CONTEXT_COLLECTION)
        task.transition(TaskStatus.EXECUTING)
        task.transition(TaskStatus.VALIDATING)
        task.transition(TaskStatus.COMPLETE)

        assert task.status == TaskStatus.COMPLETE
        assert task.retry_count == 1

    def test_fail_at_each_stage(self):
        """Failure can occur at every non-terminal stage."""
        for fail_after in [
            TaskStatus.CLONING,
            TaskStatus.CONTEXT_COLLECTION,
            TaskStatus.EXECUTING,
            TaskStatus.VALIDATING,
        ]:
            task = make_task(max_retries=1)
            # Build up to the fail_after state
            chain = [TaskStatus.CLONING, TaskStatus.CONTEXT_COLLECTION, TaskStatus.EXECUTING, TaskStatus.VALIDATING]
            for status in chain:
                task.transition(status)
                if status == fail_after:
                    break
            task.transition(TaskStatus.FAILED)
            assert task.status == TaskStatus.FAILED

    def test_exhaust_retries_then_escalate(self):
        """Fail twice with max_retries=2, then escalate."""
        task = make_task(max_retries=2)

        # First attempt
        task.transition(TaskStatus.CLONING)
        task.transition(TaskStatus.FAILED)
        task.increment_retry()
        assert task.retry_count == 1
        assert task.can_retry()

        # Second attempt
        task.transition(TaskStatus.CLONING)
        task.transition(TaskStatus.FAILED)
        task.increment_retry()
        assert task.retry_count == 2
        assert not task.can_retry()

        # Escalate
        task.transition(TaskStatus.ESCALATED)
        assert task.status == TaskStatus.ESCALATED

    def test_escalated_is_terminal(self):
        task = make_task(max_retries=1)
        task.transition(TaskStatus.CLONING)
        task.transition(TaskStatus.FAILED)
        task.increment_retry()
        task.transition(TaskStatus.ESCALATED)

        with pytest.raises(ValueError, match="Illegal transition"):
            task.transition(TaskStatus.CLONING)
        with pytest.raises(ValueError, match="Illegal transition"):
            task.transition(TaskStatus.PENDING)

    def test_max_retries_boundary(self):
        """Test boundary: max_retries=0 means no retries allowed."""
        task = make_task(max_retries=0)
        task.transition(TaskStatus.CLONING)
        task.transition(TaskStatus.FAILED)
        assert not task.can_retry()
        task.transition(TaskStatus.ESCALATED)
        assert task.status == TaskStatus.ESCALATED

    def test_failed_from_pending(self):
        """Can fail directly from PENDING (intake rejection)."""
        task = make_task()
        assert task.status == TaskStatus.PENDING
        task.transition(TaskStatus.FAILED)
        assert task.status == TaskStatus.FAILED
        assert task.can_retry()
        task.increment_retry()
        task.transition(TaskStatus.CLONING)
        assert task.status == TaskStatus.CLONING

    def test_retry_count_persists_across_retries(self):
        """retry_count accumulates across multiple retry cycles."""
        task = make_task(max_retries=3)

        for expected_count in range(1, 3):
            task.transition(TaskStatus.CLONING)
            task.transition(TaskStatus.FAILED)
            task.increment_retry()
            assert task.retry_count == expected_count
            assert task.can_retry()

        # 3rd retry — exhausts retries
        task.transition(TaskStatus.CLONING)
        task.transition(TaskStatus.FAILED)
        task.increment_retry()
        assert task.retry_count == 3
        assert not task.can_retry()
        task.transition(TaskStatus.ESCALATED)
        assert task.status == TaskStatus.ESCALATED
