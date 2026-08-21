"""
Council Decision Engine (v1.0.0)
Converts debate outcomes into approved decisions, maintains decision history, checks architectural compliance,
and provides trade-off explanations.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.software_council.models import (
    EngineeringDecision, CouncilReport
)
from mobile_factory.software_council.debate_engine import EngineeringDebateEngine


class CouncilDecisionEngine:
    """
    Council decision-making engine & decision history keeper.
    """

    def __init__(self, debate_engine: Optional[EngineeringDebateEngine] = None) -> None:
        self.debate_engine = debate_engine or EngineeringDebateEngine()
        self.decision_history: List[EngineeringDecision] = []

    def evaluate_and_decide(
        self,
        project_name: str,
        proposal: Dict[str, Any]
    ) -> CouncilReport:
        """
        Executes multi-agent council debate and produces final approved CouncilReport.

        Returns:
            CouncilReport object.
        """
        decision = self.debate_engine.run_debate(proposal, topic=f"{project_name} Architecture Review")
        self.decision_history.append(decision)

        participating = [op.agent_name for op in decision.opinions]

        risk_summary = []
        for op in decision.opinions:
            risk_summary.extend(op.risks)

        alignment = "ALIGNED" if decision.approval_status == "APPROVED" else "NON_COMPLIANT_BLOCKED"
        rec = f"Proceed with {decision.selected_solution}" if decision.approval_status == "APPROVED" else "BLOCKED: Resolve security vulnerabilities before proceeding."

        return CouncilReport(
            project_name=project_name,
            participating_agents=participating,
            decisions=[decision],
            architecture_alignment=alignment,
            risk_summary=list(set(risk_summary)),
            final_recommendation=rec
        )
