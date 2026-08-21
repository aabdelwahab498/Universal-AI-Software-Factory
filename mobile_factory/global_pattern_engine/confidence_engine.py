"""
Confidence Engine (v1.0.0)
Calculates confidence score, supporting evidence count, reliability score, and applicability rating for mined patterns.
"""

from __future__ import annotations
from typing import Dict, Any
from mobile_factory.global_pattern_engine.models import PatternConfidence, MinedPattern


class PatternConfidenceEngine:
    """
    Evaluates confidence metrics for discovered patterns.
    """

    def evaluate_pattern_confidence(self, pattern: MinedPattern) -> PatternConfidence:
        """
        Computes composite confidence and reliability scores.
        """
        conf_score = round(min(0.99, max(0.50, pattern.success_frequency * (1.0 - (0.1 / max(1, pattern.evidence_project_count))))), 3)
        reliability = round(0.95 * conf_score, 3)

        return PatternConfidence(
            pattern_id=pattern.pattern_id,
            confidence_score=conf_score,
            evidence_project_count=pattern.evidence_project_count,
            reliability_score=reliability,
            applicability="UNIVERSAL"
        )
