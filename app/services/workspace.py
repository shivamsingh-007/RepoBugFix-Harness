"""Workspace Manager — clone repo, create isolated dir, cleanup."""
from __future__ import annotations


class WorkspaceManager:
    """Manages ephemeral workspaces per task."""

    def clone(self, repo_url: str, task_id: str) -> str:
        """Clone repo into isolated temp dir. Returns workspace path."""
        # TODO: implement real git clone
        return f"/tmp/repo-bugfix-workspaces/{task_id}"

    def cleanup(self, task_id: str) -> None:
        """Remove workspace directory."""
        # TODO: implement real cleanup
        pass
