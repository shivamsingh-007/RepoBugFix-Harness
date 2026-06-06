"""
Unit tests for service stubs.
Verifies each service module can be imported and basic methods work.
"""
import pytest
from app.services.workspace import WorkspaceManager
from app.services.context import ContextCollector
from app.services.executor import Executor
from app.services.validator import ValidatorRunner, ValidationResult
from app.services.policy import PolicyEngine
from app.services.tracer import TraceLogger, TraceEvent
from app.services.result import ResultGenerator


class TestWorkspaceManager:
    def test_clone_returns_path(self):
        wm = WorkspaceManager()
        path = wm.clone("https://github.com/example/repo", "task-123")
        assert isinstance(path, str)
        assert "task-123" in path

    def test_cleanup_does_not_raise(self):
        wm = WorkspaceManager()
        wm.cleanup("task-123")  # should not raise


class TestContextCollector:
    def test_collect_returns_list(self):
        cc = ContextCollector()
        result = cc.collect("TypeError in parser.py", "/tmp/ws")
        assert isinstance(result, list)

    def test_serialize_deserialize_roundtrip(self):
        files = ["src/main.py", "tests/test_main.py"]
        serialized = ContextCollector.serialize_files(files)
        deserialized = ContextCollector.deserialize_files(serialized)
        assert deserialized == files


class TestExecutor:
    def test_run_returns_string(self):
        ex = Executor()
        diff = ex.run(["src/main.py"], "fix the bug", "/tmp/ws")
        assert isinstance(diff, str)
        assert "---" in diff


class TestValidatorRunner:
    def test_run_returns_validation_result(self):
        vr = ValidatorRunner()
        result = vr.run("/tmp/ws")
        assert isinstance(result, ValidationResult)
        assert result.passed is True


class TestPolicyEngine:
    def test_check_allows_by_default(self):
        pe = PolicyEngine()
        assert pe.check("clone", repo_url="https://example.com") is True


class TestTraceLogger:
    def test_append_returns_event(self):
        tl = TraceLogger()
        event = tl.append("CLONING", "START", "Cloning repo")
        assert isinstance(event, TraceEvent)
        assert event.stage == "CLONING"
        assert event.status == "START"
        assert event.message == "Cloning repo"

    def test_events_are_append_only(self):
        tl = TraceLogger()
        tl.append("CLONING", "START", "msg1")
        tl.append("CLONING", "DONE", "msg2")
        events = tl.get_events()
        assert len(events) == 2
        assert events[0].message == "msg1"
        assert events[1].message == "msg2"

    def test_event_has_timestamp(self):
        tl = TraceLogger()
        event = tl.append("EXECUTING", "START", "running")
        assert event.timestamp is not None
        assert "T" in event.timestamp  # ISO format check

    def test_event_to_dict(self):
        tl = TraceLogger()
        event = tl.append("VALIDATING", "PASS", "all checks pass", metadata={"tests": 5})
        d = event.to_dict()
        assert d["stage"] == "VALIDATING"
        assert d["metadata"]["tests"] == 5


class TestResultGenerator:
    def test_generate_returns_string(self):
        rg = ResultGenerator()
        result = rg.generate("--- a/f.py\n+++ b/f.py\n", "all checks pass")
        assert isinstance(result, str)
        assert "Patch" in result
