"""
Best Practice Registry (v0.19.0)
Registry storing enterprise coding best practices rules.
"""

from typing import Dict, Any, List, Optional


class BestPracticeRegistry:
    """
    Provides best practices guidelines for generation engines.
    """

    def get_best_practices(self) -> List[str]:
        """Returns list of enterprise best practice rules."""
        return [
            "Enforce strict input validation on all API endpoints",
            "Use parameterized SQL queries to prevent SQL injection",
            "Keep functions small and single-purpose (SOLID principles)",
            "Provide comprehensive docstrings for public classes"
        ]
