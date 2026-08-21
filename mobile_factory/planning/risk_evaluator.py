"""
Transformation Risk Evaluator Engine (v1.0.0)
Calculates risk levels (CRITICAL, HIGH, MEDIUM, LOW) based on affected file count, layer impact, and decision confidence.
"""

from __future__ import annotations
from typing import List
from mobile_factory.planning.models import RiskAssessment, AffectedComponent


class TransformationRiskEvaluator:
    """Evaluator component calculating risk metrics for transformation plans."""

    def evaluate_risk(
        self,
        affected_components: List[AffectedComponent],
        decision_confidence: float
    ) -> RiskAssessment:
        """Computes RiskAssessment for proposed affected components."""
        factors: List[str] = []
        mitigations: List[str] = []
        base_score = 0.2

        comp_count = len(affected_components)
        if comp_count > 5:
            base_score += 0.35
            factors.append(f"Large transformation scope ({comp_count} affected files).")
            mitigations.append("Execute step-by-step modular refactoring.")
        elif comp_count > 2:
            base_score += 0.20
            factors.append(f"Moderate scope ({comp_count} affected files).")

        # Layer impact check (Domain layer changes carry higher risk)
        has_domain = any(c.layer == "DOMAIN" for c in affected_components)
        if has_domain:
            base_score += 0.25
            factors.append("Transformation affects core Domain layer entities/usecases.")
            mitigations.append("Run comprehensive unit test suite after domain refactoring.")

        if decision_confidence < 0.80:
            base_score += 0.20
            factors.append(f"Lower decision confidence ({decision_confidence:.2f}).")
            mitigations.append("Perform manual architecture review prior to execution.")

        risk_score = min(1.0, base_score)

        if risk_score >= 0.75:
            risk_level = "CRITICAL"
        elif risk_score >= 0.55:
            risk_level = "HIGH"
        elif risk_score >= 0.35:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"

        if not mitigations:
            mitigations.append("Standard automated build and unit test verification.")

        return RiskAssessment(
            risk_level=risk_level,
            risk_score=risk_score,
            risk_factors=factors,
            mitigations=mitigations
        )
