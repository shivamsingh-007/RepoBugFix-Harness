"""Context Collector — select relevant files given an error signal."""
from __future__ import annotations

import json


class ContextCollector:
    """Parses issue body and selects relevant source files."""

    def collect(self, issue_body: str, workspace_path: str) -> list[str]:
        """Return list of relevant file paths based on error signal."""
        # TODO: implement real file selection
        return []

    @staticmethod
    def serialize_files(files: list[str]) -> str:
        """JSON-encode file list for DB storage."""
        return json.dumps(files)

    @staticmethod
    def deserialize_files(data: str) -> list[str]:
        """Decode JSON file list from DB."""
        return json.loads(data)
