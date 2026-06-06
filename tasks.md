# Task Backlog — Repo Bug-Fix Agent

## Legend
- `[ ]` not started  `[x]` done  `[~]` in progress

---

## Milestone 0 — Setup & Scaffold
- [x] Inspect repo, propose architecture
- [x] Create docs (PRD, ARCHITECTURE, tasks, progress)
- [x] Create CLAUDE.md
- [x] Scaffold project structure (dirs, __init__.py, stubs)
- [x] requirements.txt

## Milestone 1 — Core Data Layer
- [ ] Implement `TaskStatus` enum + `TaskRecord` SQLModel
- [ ] Implement `TaskRecord.transition()` with allowed-moves guard
- [ ] DB session setup (SQLite, create_all)
- [ ] Smoke tests: state machine transitions

## Milestone 2 — API Intake
- [ ] `POST /tasks` — create task, return id
- [ ] `GET /tasks/{id}` — fetch task status + metadata
- [ ] `GET /tasks/{id}/trace` — fetch trace events
- [ ] Input validation with Pydantic
- [ ] Integration test: create → fetch roundtrip

## Milestone 3 — Workspace Manager
- [ ] `clone(repo_url)` → isolated temp dir
- [ ] `cleanup(task_id)` → remove workspace
- [ ] Policy pre-flight before clone
- [ ] Unit tests with a fixture/local repo

## Milestone 4 — Context Collector
- [ ] Parse error signal / issue body for file hints
- [ ] Score and rank candidate files
- [ ] Return scoped `ContextBundle` (files + snippets)
- [ ] Unit tests with fixture repo + error signals

## Milestone 5 — Executor (Stub → Real)
- [ ] Define `ExecutorInput` / `ExecutorOutput` models
- [ ] Stub: return fixture diff for any input
- [ ] Wire controlled prompt construction
- [ ] Wire Anthropic API call (gated by policy)
- [ ] Return structured diff + explanation

## Milestone 6 — Validator
- [ ] Run pytest in workspace sandbox
- [ ] Run ruff/flake8 lint check
- [ ] Run mypy type check (optional, configurable)
- [ ] Return `ValidationResult` (pass/fail + output per check)
- [ ] Unit tests with pass/fail fixture workspaces

## Milestone 7 — Policy Engine
- [ ] File-size guard (block diffs > N lines)
- [ ] Path allowlist/denylist
- [ ] No-delete guard (block file deletions)
- [ ] Configurable rules via `config.py`
- [ ] Unit tests for each rule

## Milestone 8 — Trace Logger
- [ ] `TraceEvent` model (stage, status, message, metadata, timestamp)
- [ ] `TraceLogger.append()` writes to DB
- [ ] Query trace by task_id
- [ ] Verified via API route tests

## Milestone 9 — Result Generator
- [ ] Produce `patch_summary`: files changed, lines +/-, explanation
- [ ] Produce `pr_draft`: title, body, diff block
- [ ] Attach to TaskRecord on COMPLETE
- [ ] Unit tests with fixture diffs

## Milestone 10 — Retry & Escalation
- [ ] Retry loop in orchestrator (max_retries, backoff)
- [ ] ESCALATED status + escalation reason
- [ ] Human-review checkpoint hook (log + pause)
- [ ] Integration test: force failure → retry → escalate

## Milestone 11 — Observability & Polish
- [ ] Structured JSON logging (replace print stubs)
- [ ] `/health` and `/metrics` endpoints
- [ ] README with quickstart
- [ ] End-to-end demo script against a real fixture repo
