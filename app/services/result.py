"""Result Generator — produce patch summary or PR draft."""
from __future__ import annotations


class ResultGenerator:
    """Generates output from validated diffs."""

    def generate(self, diff: str, validation_output: str) -> str:
        """Produce a patch summary from validated diff."""
        # TODO: implement real summary generation
        return f"Patch applied. Diff length: {len(diff)} chars."
