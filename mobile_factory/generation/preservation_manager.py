"""
Code Preservation Engine (v1.0.0)
Preserves existing comments, docstrings, and formatting in unchanged code regions to minimize generated diffs.
"""

from __future__ import annotations
from typing import List, Dict


class CodePreservationManager:
    """Preservation manager ensuring comments and un-edited code blocks remain intact."""

    def merge_preserved_comments(
        self,
        original_code: str,
        generated_code: str
    ) -> str:
        """Merges top-of-file comments or docstrings from original_code into generated_code."""
        if not original_code:
            return generated_code

        orig_lines = original_code.splitlines()
        top_comments: List[str] = []

        for line in orig_lines:
            stripped = line.strip()
            if stripped.startswith("//") or stripped.startswith("/*") or stripped.startswith("*"):
                top_comments.append(line)
            elif not stripped:
                continue
            else:
                break

        if top_comments:
            comment_block = "\n".join(top_comments)
            if not generated_code.startswith("//"):
                return f"{comment_block}\n\n{generated_code}"

        return generated_code
