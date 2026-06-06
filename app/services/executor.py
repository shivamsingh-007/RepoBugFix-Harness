"""Executor — controlled LLM-assisted fix attempt (stubbed for MVP)."""
from __future__ import annotations


class Executor:
    """Attempts a fix given context. Currently returns a fixture diff."""

    def run(self, context_files: list[str], issue_body: str, workspace_path: str) -> str:
        """Run fix attempt. Returns diff string."""
        # TODO: wire real LLM call
        return "--- a/example.py\n+++ b/example.py\n@@ -1 +1 @@\n-old\n+new"
