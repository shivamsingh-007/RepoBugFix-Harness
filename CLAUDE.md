# CLAUDE.md — Repo Bug-Fix Agent

## Project Purpose
Portfolio project demonstrating harness engineering around an AI-assisted bug-fix workflow.
The focus is **not** "AI magically fixes bugs" — it's the controlled execution harness:
task decomposition, scoped context, tool gating, validation, retries, observability, and safe escalation.

## Stack
- **Backend**: Python 3.11+, FastAPI, SQLModel (SQLite for MVP)
- **Testing**: pytest
- **Config**: pydantic-settings

## Key Conventions
- All service classes live in `app/services/` — one responsibility each.
- `TaskRecord` (in `app/models/task.py`) is the central data entity.
- State transitions happen **only** through `TaskRecord.transition(new_status)` — never set `.status` directly.
- Trace events are written via `TraceLogger` — don't use `print()` for execution events.
- Never clone a repo outside `WorkspaceManager` — workspace isolation is a hard rule.
- LLM calls are stubbed — `executor.py` has a clear TODO marker for wiring real calls.

## Running Locally
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
pytest tests/
```

## Milestone Tracking
See `docs/progress.md` for current status and next steps.
