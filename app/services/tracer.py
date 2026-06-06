"""Trace Logger — append-only structured events."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


class TraceEvent:
    """Single trace event."""

    def __init__(self, stage: str, status: str, message: str, metadata: dict[str, Any] | None = None) -> None:
        self.stage = stage
        self.status = status
        self.message = message
        self.metadata = metadata or {}
        self.timestamp = datetime.now(timezone.utc).isoformat()

    def to_dict(self) -> dict[str, Any]:
        return {
            "stage": self.stage,
            "status": self.status,
            "message": self.message,
            "metadata": self.metadata,
            "timestamp": self.timestamp,
        }


class TraceLogger:
    """Append-only trace logger for task execution."""

    def __init__(self) -> None:
        self._events: list[TraceEvent] = []

    def append(self, stage: str, status: str, message: str, metadata: dict[str, Any] | None = None) -> TraceEvent:
        """Append a trace event."""
        event = TraceEvent(stage=stage, status=status, message=message, metadata=metadata)
        self._events.append(event)
        return event

    def get_events(self) -> list[TraceEvent]:
        """Return all trace events."""
        return list(self._events)
