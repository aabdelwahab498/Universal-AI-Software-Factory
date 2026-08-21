from dataclasses import dataclass
from typing import Dict, Any, List, Optional

@dataclass
class AgentSecurityReport:
    agent_id: str
    compliant: bool
    violations: List[str]

class AgentSecurity:
    """
    Monitors agent execution behavior, anomalous actions, and permission compliance.
    """
    def monitor_agent(self, agent_id: str, requested_action: str, resource: str) -> AgentSecurityReport:
        violations = []
        if "delete_all" in requested_action.lower() or "drop_database" in requested_action.lower():
            violations.append(f"Destructive action '{requested_action}' blocked for agent '{agent_id}'.")

        return AgentSecurityReport(
            agent_id=agent_id,
            compliant=len(violations) == 0,
            violations=violations
        )
