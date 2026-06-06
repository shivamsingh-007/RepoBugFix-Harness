# PRD — Repo Bug-Fix Agent

## Problem
Engineering teams receive bug reports and failing CI signals that require triaging, context gathering, and a fix attempt before a human reviews. This is repetitive, context-heavy work. A harness that automates the scoped workflow — while keeping humans in control at key gates — reduces toil and showcases agentic workflow engineering.

## Goals
1. Accept a bug task (via API or webhook) referencing a repo + issue/CI signal.
2. Clone the repo into an isolated workspace.
3. Collect scoped context (relevant files, test output, error traces).
4. Run a controlled fix workflow (AI-assisted, fully gated).
5. Validate results: tests, lint, type checks, policy rules.
6. Produce a patch summary or PR draft for human review.
7. Log full execution traces for observability.

## Non-Goals (MVP)
- Full autonomous merging without human approval.
- Multi-repo or monorepo-specific handling.
- Real-time streaming UI.
- Production-grade auth.

## Success Criteria (MVP)
- A `POST /tasks` call creates a task and runs through the full lifecycle.
- Each stage (workspace, context, execute, validate, result) is independently observable.
- A failed validation blocks the result and triggers the retry/escalation path.
- All state transitions are logged with timestamps and metadata.

## Users
- **Portfolio reviewer**: reads the code to assess harness engineering quality.
- **Engineer (me)**: runs the system end-to-end on a real or fixture repo.

## Task Lifecycle
```
PENDING → CLONING → CONTEXT_COLLECTION → EXECUTING → VALIDATING → COMPLETE
                                                              ↓
                                                        FAILED / ESCALATED
```

## Constraints
- Workspace is ephemeral: cleaned up after task completes or on explicit teardown.
- Policy engine can veto any action before it executes.
- Retries are bounded (max 3 by default, configurable).
