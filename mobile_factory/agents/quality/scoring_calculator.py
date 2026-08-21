"""
Quality Scoring Engine (v1.0.0)
Calculates normalized architecture, maintainability, dependency health, flutter practice, and overall quality scores.
"""

from __future__ import annotations
from typing import List, Dict
from mobile_factory.agents.quality.models import QualityScore, QualityFinding
from mobile_factory.agents.semantic_connector import SemanticKnowledgeProvider


class QualityScoreCalculator:
    """Calculator engine producing normalized quality scores (0.0 to 1.0) based on findings and metrics."""

    def calculate_scores(
        self,
        knowledge_provider: SemanticKnowledgeProvider,
        rule_findings: List[QualityFinding],
        practice_findings: List[QualityFinding]
    ) -> QualityScore:
        """Computes QualityScore dataclass based on discovered defects and codebase metrics."""
        all_findings = rule_findings + practice_findings

        # Base sub-scores
        arch_score = knowledge_provider.get_architecture_confidence().score
        maint_score = 1.0
        dep_score = 1.0
        practice_score = 1.0

        # Deductions per severity
        for f in all_findings:
            deduction = 0.15 if f.severity == "CRITICAL" else (0.08 if f.severity == "ERROR" else 0.03)

            if f.rule_id in ["LARGE_CLASS", "LARGE_METHOD_PARAMETERS", "DUPLICATE_RESPONSIBILITY"]:
                maint_score = max(0.0, maint_score - deduction)
            elif f.rule_id in ["CIRCULAR_DEPENDENCY", "UNCONNECTED_COMPONENT"]:
                dep_score = max(0.0, dep_score - deduction)
            elif f.rule_id in ["MISSING_STATE_MANAGEMENT_SIGNAL", "ASYNC_VOID_METHOD"]:
                practice_score = max(0.0, practice_score - deduction)

        # Overall weighted average
        overall = (arch_score * 0.35) + (maint_score * 0.25) + (dep_score * 0.25) + (practice_score * 0.15)

        return QualityScore(
            architecture_score=arch_score,
            maintainability_score=maint_score,
            dependency_health_score=dep_score,
            flutter_practice_score=practice_score,
            overall_score=min(1.0, max(0.0, overall))
        )
