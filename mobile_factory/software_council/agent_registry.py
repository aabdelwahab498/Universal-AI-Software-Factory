"""
Agent Registry (v1.0.0)
Registers, manages, and routes engineering problems to expert AI agents based on role capabilities.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional, Type
from mobile_factory.software_council.models import AgentRole


class AgentRegistry:
    """
    Registry for managing specialized software engineering AI agents.
    """

    def __init__(self) -> None:
        self._agents: Dict[AgentRole, Any] = {}
        self._capabilities: Dict[AgentRole, List[str]] = {
            AgentRole.SOFTWARE_ARCHITECT: ["architecture_review", "pattern_selection", "scalability_analysis"],
            AgentRole.BACKEND_ENGINEER: ["api_design_review", "business_logic_validation", "cqrs_assessment"],
            AgentRole.FRONTEND_ENGINEER: ["ui_architecture", "state_management", "frontend_performance"],
            AgentRole.MOBILE_ENGINEER: ["flutter_architecture", "mobile_optimization"],
            AgentRole.DATABASE_ARCHITECT: ["schema_review", "indexing", "normalization"],
            AgentRole.SECURITY_ENGINEER: ["owasp_review", "authentication", "authorization", "vulnerability_scan"],
            AgentRole.DEVOPS_ENGINEER: ["docker", "kubernetes", "cicd", "deployment"],
            AgentRole.AI_ENGINEER: ["ai_pipelines", "rag_architecture", "agent_workflows"],
            AgentRole.QA_ENGINEER: ["test_strategy", "quality_gates"],
            AgentRole.PERFORMANCE_ENGINEER: ["bottleneck_analysis", "optimization"]
        }

    def register_agent(self, role: AgentRole, agent_instance: Any) -> None:
        """Registers an agent instance for a given role."""
        self._agents[role] = agent_instance

    def get_agent(self, role: AgentRole) -> Optional[Any]:
        """Retrieves a registered agent instance by role."""
        return self._agents.get(role)

    def list_registered_agents(self) -> List[AgentRole]:
        """Returns list of registered agent roles."""
        return list(self._agents.keys())

    def route_problem(self, problem_category: str) -> List[Any]:
        """
        Routes a given problem category to the appropriate expert agents.

        Returns:
            List of matching agent instances.
        """
        category_lower = problem_category.lower()
        matching_agents = []

        for role, capabilities in self._capabilities.items():
            if any(cap in category_lower for cap in capabilities) or role.value.lower() in category_lower:
                agent = self.get_agent(role)
                if agent:
                    matching_agents.append(agent)

        if not matching_agents and AgentRole.SOFTWARE_ARCHITECT in self._agents:
            matching_agents.append(self._agents[AgentRole.SOFTWARE_ARCHITECT])

        return matching_agents
