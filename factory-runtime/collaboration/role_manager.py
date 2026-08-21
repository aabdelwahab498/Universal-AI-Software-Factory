from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, Any, List, Set, Optional

class AgentRole(str, Enum):
    ARCHITECT = "ARCHITECT"
    IMPLEMENTER = "IMPLEMENTER"
    REVIEWER = "REVIEWER"
    TESTER = "TESTER"
    SECURITY_AUDITOR = "SECURITY_AUDITOR"
    OPTIMIZER = "OPTIMIZER"
    PLANNER = "PLANNER"
    RESEARCHER = "RESEARCHER"

@dataclass
class RoleDefinition:
    role: AgentRole
    authority_level: int  # 1 to 100 (Architect=100, Security=90, Reviewer=80, etc.)
    capabilities: List[str] = field(default_factory=list)

class RoleManager:
    """
    Manages agent roles, authority levels, and role capability mappings.
    """
    DEFAULT_ROLE_AUTHORITIES = {
        AgentRole.ARCHITECT: RoleDefinition(role=AgentRole.ARCHITECT, authority_level=100, capabilities=["approve_architecture", "override_decision"]),
        AgentRole.SECURITY_AUDITOR: RoleDefinition(role=AgentRole.SECURITY_AUDITOR, authority_level=90, capabilities=["security_veto", "audit_code"]),
        AgentRole.REVIEWER: RoleDefinition(role=AgentRole.REVIEWER, authority_level=80, capabilities=["review_code", "approve_pr"]),
        AgentRole.PLANNER: RoleDefinition(role=AgentRole.PLANNER, authority_level=75, capabilities=["create_plan", "delegate_task"]),
        AgentRole.TESTER: RoleDefinition(role=AgentRole.TESTER, authority_level=70, capabilities=["run_tests", "report_bugs"]),
        AgentRole.OPTIMIZER: RoleDefinition(role=AgentRole.OPTIMIZER, authority_level=65, capabilities=["perf_profile"]),
        AgentRole.RESEARCHER: RoleDefinition(role=AgentRole.RESEARCHER, authority_level=60, capabilities=["tech_scout"]),
        AgentRole.IMPLEMENTER: RoleDefinition(role=AgentRole.IMPLEMENTER, authority_level=50, capabilities=["write_code"])
    }

    def __init__(self):
        self._agent_roles: Dict[str, Set[AgentRole]] = {}

    def assign_role(self, agent_id: str, role: AgentRole) -> None:
        if agent_id not in self._agent_roles:
            self._agent_roles[agent_id] = set()
        self._agent_roles[agent_id].add(role)

    def remove_role(self, agent_id: str, role: AgentRole) -> bool:
        if agent_id in self._agent_roles and role in self._agent_roles[agent_id]:
            self._agent_roles[agent_id].remove(role)
            return True
        return False

    def get_roles(self, agent_id: str) -> Set[AgentRole]:
        return self._agent_roles.get(agent_id, set())

    def get_max_authority(self, agent_id: str) -> int:
        roles = self.get_roles(agent_id)
        if not roles:
            return 10
        return max(self.DEFAULT_ROLE_AUTHORITIES[r].authority_level for r in roles)

    def has_capability(self, agent_id: str, capability: str) -> bool:
        roles = self.get_roles(agent_id)
        for r in roles:
            def_obj = self.DEFAULT_ROLE_AUTHORITIES.get(r)
            if def_obj and capability in def_obj.capabilities:
                return True
        return False
