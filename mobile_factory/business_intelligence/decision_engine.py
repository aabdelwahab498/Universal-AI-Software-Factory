"""
Economic Decision Engine (v1.0.0)
Formulates strategic economic recommendations and investment decisions (e.g. Build MVP first, Reduce AI model cost, Choose PostgreSQL, Use modular monolith).
"""

from __future__ import annotations
import uuid
from typing import Dict, Any, List, Optional
from mobile_factory.business_intelligence.models import (
    InvestmentDecision, ROIAnalysis, MarketAnalysis, CostEstimate
)


class EconomicDecisionEngine:
    """
    Autonomous economic decision-making engine emitting InvestmentDecision.
    """

    def evaluate_decision(
        self,
        roi_analysis: ROIAnalysis,
        market_analysis: MarketAnalysis,
        cost_estimate: CostEstimate,
        unprofitable: bool = False
    ) -> InvestmentDecision:
        """
        Formulates strategic investment decision and actionable economic steps.

        Returns:
            InvestmentDecision object.
        """
        decision_id = f"DEC-{uuid.uuid4().hex[:8].upper()}"

        if unprofitable or roi_analysis.roi_score < 10.0 or roi_analysis.payback_period_months > 36:
            return InvestmentDecision(
                decision_id=decision_id,
                recommendation="REJECT_UNPROFITABLE",
                reasoning="Project demonstrates severe financial deficit, high development cost, and unacceptable payback period (>36 months).",
                approved=False,
                strategic_actions=[
                    "Pivot business model or reduce initial scope",
                    "Lower infrastructure fixed overhead",
                    "Re-evaluate customer willingness to pay"
                ]
            )

        actions = [
            "Build MVP first using Modular Monolith architecture",
            "Reduce AI model cost via prompt caching & model tiering",
            "Choose PostgreSQL instead of expensive commercial database",
            "Deploy on automated Kubernetes cluster with scale-to-zero compute"
        ]

        if roi_analysis.roi_score >= 80.0:
            rec = "PROCEED_FULL_BUILD"
            reasoning = f"Project exhibits outstanding economic metrics: {roi_analysis.roi_score:.1f}% ROI, {roi_analysis.payback_period_months} month payback."
        else:
            rec = "BUILD_MVP_FIRST"
            reasoning = f"Project demonstrates positive ROI ({roi_analysis.roi_score:.1f}%). Recommend phased MVP rollout to minimize upfront burn."

        return InvestmentDecision(
            decision_id=decision_id,
            recommendation=rec,
            reasoning=reasoning,
            approved=True,
            strategic_actions=actions
        )
