"""
Core task model and state machine.

All status transitions go through TaskRecord.transition() — never set .status directly.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import Optional

from sqlmodel import Field, SQLModel


class TaskStatus(str, Enum):
    PENDING = "PENDING"
    CLONING = "CLONING"
    CONTEXT_COLLECTION = "CONTEXT_COLLECTION"
    EXECUTING = "EXECUTING"
    VALIDATING = "VALIDATING"
    COMPLETE = "COMPLETE"
    FAILED = "FAILED"
    ESCALATED = "ESCALATED"


# Allowed forward (and recovery) transitions
_ALLOWED_TRANSITIONS: dict[TaskStatus, set[TaskStatus]] = {
    TaskStatus.PENDING: {TaskStatus.CLONING, TaskStatus.FAILED},
    TaskStatus.CLONING: {TaskStatus.CONTEXT_COLLECTION, TaskStatus.FAILED},
    TaskStatus.CONTEXT_COLLECTION: {TaskStatus.EXECUTING, TaskStatus.FAILED},
    TaskStatus.EXECUTING: {TaskStatus.VALIDATING, TaskStatus.FAILED},
    TaskStatus.VALIDATING: {TaskStatus.COMPLETE, TaskStatus.FAILED},
    TaskStatus.FAILED: {TaskStatus.CLONING, TaskStatus.ESCALATED},  # retry re-enters at CLONING
    TaskStatus.COMPLETE: set(),
    TaskStatus.ESCALATED: set(),
}


class TaskRecord(SQLModel, table=True):
    """Persistent task entity. Created at intake; updated throughout the pipeline."""

    id: Optional[str] = Field(
        default_factory=lambda: str(uuid.uuid4()), primary_key=True
    )
    status: TaskStatus = Field(default=TaskStatus.PENDING)

    repo_url: str
    issue_body: str

    workspace_path: Optional[str] = None
    context_files: str = Field(default="[]")   # JSON-encoded list[str] (SQLite compat)
    result_summary: Optional[str] = None
    error_message: Optional[str] = None

    retry_count: int = Field(default=0)
    max_retries: int = Field(default=3)

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    # ------------------------------------------------------------------
    # State machine
    # ------------------------------------------------------------------

    def transition(self, new_status: TaskStatus) -> None:
        """
        Move to new_status if the transition is allowed.
        Raises ValueError on illegal moves.
        Updates updated_at automatically.
        """
        allowed = _ALLOWED_TRANSITIONS.get(self.status, set())
        if new_status not in allowed:
            raise ValueError(
                f"Illegal transition: {self.status} → {new_status}. "
                f"Allowed: {allowed or 'none (terminal state)'}"
            )
        self.status = new_status
        self.updated_at = datetime.now(timezone.utc)

    def can_retry(self) -> bool:
        return self.retry_count < self.max_retries

    def increment_retry(self) -> None:
        self.retry_count += 1
        self.updated_at = datetime.now(timezone.utc)
