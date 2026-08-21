"""
Priority Evaluation System (v1.0.0)
Calculates impact, risk, confidence, and priority levels (CRITICAL, HIGH, MEDIUM, LOW) for findings and recommendations.
"""

from __future__ import annotations
from typing import Dict, Any, List


class PriorityEvaluator:
    """Evaluator component ranking findings and recommendations by impact, risk, and confidence."""

    def evaluate_priority(self, item: Dict[str, Any]) -> str:
        """Determines priority string (CRITICAL, HIGH, MEDIUM, LOW) for a finding or recommendation."""
        severity = item.get("severity", "").upper()
        priority = item.get("priority", "").upper()

        if severity == "CRITICAL" or priority == "CRITICAL":
            return "CRITICAL"
        if severity == "ERROR" or priority == "HIGH":
            return "HIGH"
        if severity == "WARNING" or priority == "MEDIUM":
            return "MEDIUM"

        # Check affected components length
        affected = item.get("affected_components", [])
        if len(affected) > 5:
            return "HIGH"
        elif len(affected) > 2:
            return "MEDIUM"

        return "LOW"

    def rank_recommendations(self, recommendations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Ranks recommendations in descending order of priority."""
        priority_weight = {"CRITICAL": 4, "HIGH": 3, "MEDIUM": 2, "LOW": 1}

        def sort_key(rec: Dict[str, Any]) -> int:
            p = self.evaluate_priority(rec)
            return priority_weight.get(p, 1)

        return sorted(recommendations, key=sort_key, reverse=True)
