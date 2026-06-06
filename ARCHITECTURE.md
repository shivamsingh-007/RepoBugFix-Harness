# Architecture — Repo Bug-Fix Agent

## Overview

```
┌─────────────────────────────────────────────────────┐
│                  FastAPI (app/main.py)               │
│   POST /tasks   GET /tasks/{id}   GET /tasks/{id}/trace │
└────────────────────┬────────────────────────────────┘
                     │ creates TaskRecord
                     ▼
┌─────────────────────────────────────────────────────┐
│              Task Orchestrator (executor.py)         │
│  Drives state machine: calls each service in order  │
└──┬──────────┬──────────┬───────────┬────────────────┘
   │          │          │           │
   ▼          ▼          ▼           ▼
Workspace  Context   Validator   PolicyEngine
Manager   Collector   Runner      (guardrails)
   │          │          │           │
   └──────────┴──────────┴───────────┘
                     │
                     ▼
            TraceLogger  →  SQLite (task_traces table)
                     │
                     ▼
            ResultGenerator  →  patch_summary / pr_draft
```

## Module Responsibilities

| Module | File | Responsibility |
|---|---|---|
| API routes | `app/api/routes.py` | HTTP surface; validates input; delegates to orchestrator |
| Task model | `app/models/task.py` | `TaskRecord` entity + `TaskStatus` state machine |
| DB session | `app/db.py` | SQLite engine + session factory |
| Workspace | `app/services/workspace.py` | Clone repo, create isolated dir, cleanup |
| Context | `app/services/context.py` | Select relevant files given error signal |
| Executor | `app/services/executor.py` | Controlled LLM-assisted fix attempt (stubbed for MVP) |
| Validator | `app/services/validator.py` | Run tests, lint, type checks; return pass/fail + output |
| Policy | `app/services/policy.py` | Guardrail checks before any destructive action |
| Tracer | `app/services/tracer.py` | Append structured trace events to TaskRecord |
| Result | `app/services/result.py` | Generate patch summary or PR draft from validated diff |

## Data Model (core)

```python
class TaskRecord:
    id: UUID
    status: TaskStatus          # state machine
    repo_url: str
    issue_body: str
    workspace_path: str | None
    context_files: list[str]
    retry_count: int
    max_retries: int
    trace: list[TraceEvent]
    result_summary: str | None
    created_at: datetime
    updated_at: datetime
```

## State Machine

```
PENDING
  → CLONING          (WorkspaceManager.clone)
  → CONTEXT_COLLECTION (ContextCollector.collect)
  → EXECUTING        (Executor.run)
  → VALIDATING       (ValidatorRunner.run)
  → COMPLETE         (ResultGenerator.generate)
  → FAILED           (any stage, triggers retry or escalation)
  → ESCALATED        (retry limit hit, needs human)
```

## Key Design Decisions

1. **State transitions are guarded**: `TaskRecord.transition()` validates allowed moves.
2. **Policy checks are pre-flight**: `PolicyEngine.check()` is called before workspace write ops.
3. **Validation is a hard gate**: executor output is never surfaced without passing validation.
4. **Tracer is append-only**: trace events are never edited; gives full audit trail.
5. **Executor is stubbed**: clean interface makes it easy to wire real LLM calls later.
6. **Workspace is ephemeral**: always cleaned up; no persistent state in the sandbox.

## MVP Simplifications
- Synchronous execution (no task queue yet).
- SQLite via SQLModel (Postgres-ready with zero schema changes).
- No auth (portfolio demo).
- LLM calls stubbed with a fixture diff.
