from dataclasses import dataclass, field
from typing import Dict, Any, List, Set, Optional
from .role_manager import RoleManager, AgentRole

@dataclass
class AgentTeam:
    team_id: str
    name: str
    members: Dict[str, Set[AgentRole]] = field(default_factory=dict)
    active: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)

class TeamManager:
    """
    Manages multi-agent team lifecycle, pre-configured software teams, and member roles.
    """
    def __init__(self, role_manager: Optional[RoleManager] = None):
        self.role_manager = role_manager or RoleManager()
        self._teams: Dict[str, AgentTeam] = {}

    def create_team(self, team_id: str, name: str) -> AgentTeam:
        team = AgentTeam(team_id=team_id, name=name)
        self._teams[team_id] = team
        return team

    def add_agent(self, team_id: str, agent_id: str, roles: List[AgentRole]) -> bool:
        team = self._teams.get(team_id)
        if not team:
            return False
        if agent_id not in team.members:
            team.members[agent_id] = set()
        for r in roles:
            team.members[agent_id].add(r)
            self.role_manager.assign_role(agent_id, r)
        return True

    def remove_agent(self, team_id: str, agent_id: str) -> bool:
        team = self._teams.get(team_id)
        if team and agent_id in team.members:
            team.members.pop(agent_id, None)
            return True
        return False

    def create_software_engineering_team(self, team_id: str = "software_eng_team") -> AgentTeam:
        """
        Creates standard SoftwareEngineeringTeam holding Architect, Backend, Frontend, Database, Security, QA, and DevOps roles.
        """
        team = self.create_team(team_id, "Software Engineering Team")
        self.add_agent(team_id, "architect-agent", [AgentRole.ARCHITECT, AgentRole.PLANNER])
        self.add_agent(team_id, "backend-agent", [AgentRole.IMPLEMENTER])
        self.add_agent(team_id, "frontend-agent", [AgentRole.IMPLEMENTER])
        self.add_agent(team_id, "database-agent", [AgentRole.IMPLEMENTER, AgentRole.OPTIMIZER])
        self.add_agent(team_id, "security-agent", [AgentRole.SECURITY_AUDITOR])
        self.add_agent(team_id, "qa-agent", [AgentRole.TESTER, AgentRole.REVIEWER])
        return team

    def get_team(self, team_id: str) -> Optional[AgentTeam]:
        return self._teams.get(team_id)

    def monitor_health(self, team_id: str) -> Dict[str, Any]:
        team = self.get_team(team_id)
        if not team:
            return {"status": "UNKNOWN"}
        return {
            "team_id": team_id,
            "active": team.active,
            "member_count": len(team.members),
            "members": {a: [r.value for r in roles] for a, roles in team.members.items()}
        }

    def destroy_team(self, team_id: str) -> bool:
        team = self._teams.pop(team_id, None)
        if team:
            team.active = False
            return True
        return False
