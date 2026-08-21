"""
Engineering Debate Engine (v1.0.0)
Orchestrates multi-agent technical discussions, weighted voting, confidence scoring, conflict detection,
solution ranking, and risk analysis.
"""

from __future__ import annotations
import uuid
from typing import Dict, Any, List, Optional
from mobile_factory.software_council.models import (
    AgentRole, AgentOpinion, EngineeringDecision
)
from mobile_factory.software_council.agent_registry import AgentRegistry
from mobile_factory.software_council.engineering_agents import (
    SoftwareArchitectAgent, BackendEngineerAgent, FrontendEngineerAgent,
    MobileEngineerAgent, DatabaseArchitectAgent, SecurityEngineerAgent,
    DevOpsEngineerAgent, AIEngineerAgent, QAEngineerAgent, PerformanceEngineerAgent
)


class EngineeringDebateEngine:
    """
    Multi-Agent Debate & Consensus Engine.
    """

    def __init__(self, registry: Optional[AgentRegistry] = None) -> None:
        self.registry = registry or AgentRegistry()
        self._initialize_default_agents()

    def _initialize_default_agents(self) -> None:
        """Instantiates and registers all 10 specialized engineering agents."""
        agents = [
            SoftwareArchitectAgent(),
            BackendEngineerAgent(),
            FrontendEngineerAgent(),
            MobileEngineerAgent(),
            DatabaseArchitectAgent(),
            SecurityEngineerAgent(),
            DevOpsEngineerAgent(),
            AIEngineerAgent(),
            QAEngineerAgent(),
            PerformanceEngineerAgent()
        ]
        for agent in agents:
            self.registry.register_agent(agent.role, agent)

    def run_debate(self, proposal: Dict[str, Any], topic: str = "System Architecture Review") -> EngineeringDecision:
        """
        Runs multi-agent evaluation and debate over an architectural proposal.

        Returns:
            EngineeringDecision object.
        """
        opinions: List[AgentOpinion] = []
        registered_roles = self.registry.list_registered_agents()

        for role in registered_roles:
            agent = self.registry.get_agent(role)
            if agent:
                opinion = agent.evaluate_proposal(proposal)
                opinions.append(opinion)

        # Detect Security Agent Veto or Unsafe Architecture
        sec_opinions = [op for op in opinions if op.role == AgentRole.SECURITY_ENGINEER]
        if sec_opinions and "REJECTED_UNSAFE" in sec_opinions[0].proposed_solution:
            return EngineeringDecision(
                decision_id=f"DEC-{uuid.uuid4().hex[:8].upper()}",
                topic=topic,
                opinions=opinions,
                selected_solution="BLOCKED_BY_SECURITY",
                rejected_options=[op.proposed_solution for op in opinions if op.proposed_solution != "REJECTED_UNSAFE_SECURITY"],
                reasoning="Security Engineer Veto: Unsafe credentials or security violations detected in proposal.",
                confidence=1.0,
                approval_status="BLOCKED"
            )

        # Weighted voting & confidence calculation
        solutions_score: Dict[str, float] = {}
        total_weight = 0.0

        role_weights = {
            AgentRole.SOFTWARE_ARCHITECT: 1.5,
            AgentRole.SECURITY_ENGINEER: 1.5,
            AgentRole.AI_ENGINEER: 1.2,
            AgentRole.DATABASE_ARCHITECT: 1.2,
            AgentRole.BACKEND_ENGINEER: 1.0,
            AgentRole.FRONTEND_ENGINEER: 1.0,
            AgentRole.MOBILE_ENGINEER: 1.0,
            AgentRole.DEVOPS_ENGINEER: 1.0,
            AgentRole.QA_ENGINEER: 1.0,
            AgentRole.PERFORMANCE_ENGINEER: 1.0
        }

        for op in opinions:
            w = role_weights.get(op.role, 1.0)
            score = op.confidence_score * w
            sol = op.proposed_solution
            solutions_score[sol] = solutions_score.get(sol, 0.0) + score
            total_weight += w

        # Rank solutions
        ranked = sorted(solutions_score.items(), key=lambda x: x[1], reverse=True)
        selected_sol = ranked[0][0] if ranked else "Clean Architecture"
        rejected = [s[0] for s in ranked[1:]]

        # Extract architect reasoning
        arch_op = next((op for op in opinions if op.role == AgentRole.SOFTWARE_ARCHITECT), None)
        reasoning = arch_op.analysis if arch_op else f"Council consensus selected {selected_sol} with highest confidence score."

        avg_confidence = sum(op.confidence_score for op in opinions) / len(opinions) if opinions else 1.0

        return EngineeringDecision(
            decision_id=f"DEC-{uuid.uuid4().hex[:8].upper()}",
            topic=topic,
            opinions=opinions,
            selected_solution=selected_sol,
            rejected_options=rejected,
            reasoning=reasoning,
            confidence=avg_confidence,
            approval_status="APPROVED"
        )
