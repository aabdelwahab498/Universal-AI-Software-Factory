from dataclasses import dataclass
from typing import Dict, Any, List, Optional
from .role_manager import RoleManager, AgentRole

@dataclass
class ConflictResolution:
    conflict_type: str  # code, architecture, technology, requirement
    chosen_solution: Dict[str, Any]
    resolved_by: str
    strategy_used: str

class ConflictResolver:
    """
    Handles multi-agent conflict resolution across code, architecture, technology, and requirement disputes.
    """
    def __init__(self, role_manager: Optional[RoleManager] = None):
        self.role_manager = role_manager or RoleManager()

    def resolve_conflict(
        self,
        conflict_type: str,
        proposals: Dict[str, Dict[str, Any]],  # agent_id -> proposal_payload
        fallback_human_escalation: bool = True
    ) -> ConflictResolution:
        if not proposals:
            raise ValueError("No proposals provided for conflict resolution")

        # 1. Check for Security Veto / Security Authority
        if conflict_type in ["code", "technology"]:
            for agent_id, payload in proposals.items():
                if self.role_manager.has_capability(agent_id, "security_veto"):
                    return ConflictResolution(
                        conflict_type=conflict_type,
                        chosen_solution=payload,
                        resolved_by=agent_id,
                        strategy_used="SECURITY_AUTHORITY"
                    )

        # 2. Check for Architect Authority
        if conflict_type in ["architecture", "technology", "requirement"]:
            for agent_id, payload in proposals.items():
                if self.role_manager.has_capability(agent_id, "approve_architecture"):
                    return ConflictResolution(
                        conflict_type=conflict_type,
                        chosen_solution=payload,
                        resolved_by=agent_id,
                        strategy_used="ARCHITECTURE_AUTHORITY"
                    )

        # 3. Priority Rules (highest authority agent wins)
        highest_agent = max(proposals.keys(), key=lambda a: self.role_manager.get_max_authority(a))
        return ConflictResolution(
            conflict_type=conflict_type,
            chosen_solution=proposals[highest_agent],
            resolved_by=highest_agent,
            strategy_used="PRIORITY_RULES"
        )
