"""API routes for task management."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter()


class TaskCreate(BaseModel):
    """Request body for creating a task."""
    repo_url: str
    issue_body: str


class TaskResponse(BaseModel):
    """Response body for task status."""
    id: str
    status: str
    repo_url: str
    issue_body: str
    retry_count: int
    max_retries: int


@router.post("/tasks", response_model=TaskResponse)
def create_task(body: TaskCreate) -> TaskResponse:
    """Create a new bug-fix task."""
    # TODO: implement DB persistence and orchestrator trigger
    raise HTTPException(status_code=501, detail="Not yet implemented — Milestone 2")


@router.get("/tasks/{task_id}", response_model=TaskResponse)
def get_task(task_id: str) -> TaskResponse:
    """Fetch task status and metadata."""
    # TODO: implement DB lookup
    raise HTTPException(status_code=501, detail="Not yet implemented — Milestone 2")


@router.get("/tasks/{task_id}/trace")
def get_trace(task_id: str) -> dict:
    """Fetch trace events for a task."""
    # TODO: implement trace query
    raise HTTPException(status_code=501, detail="Not yet implemented — Milestone 2")
