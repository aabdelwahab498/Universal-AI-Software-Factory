"""
Change Detector (v0.19.0)
AST and diff change detector analyzing updated requirement specifications.
"""

from typing import Dict, Any, List, Optional


class ChangeDetector:
    """
    Detects changes between requirement versions.
    """

    def detect_changes(self, old_reqs: Dict[str, Any], new_reqs: Dict[str, Any]) -> List[str]:
        """Returns list of modified feature keys."""
        modified = []
        for key in new_reqs:
            if key not in old_reqs or old_reqs[key] != new_reqs[key]:
                modified.append(key)
        return modified
