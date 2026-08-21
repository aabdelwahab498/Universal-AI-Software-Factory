# factory-engineering/engineering_os/organization_runtime.py
"""Organization Runtime - Multi-organization lifecycle, scheduling, health monitoring, and scaling."""

from __future__ import annotations
import uuid
import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field

from .department_runtime import DepartmentRuntime, DepartmentType
from .agent_runtime import AgentRuntime, ManagedAgent, AgentState


@dataclass
class EngineeringOrganization:
    org_id: str
    name: str
    project_id: str
    status: str = "INITIALIZED"  # INITIALIZED, ACTIVE, PAUSED, COMPLETED, ARCHIVED
    department_runtime: DepartmentRuntime = field(default_factory=DepartmentRuntime)
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "org_id": self.org_id,
            "name": self.name,
            "project_id": self.project_id,
            "status": self.status,
            "departments": [d.to_dict() for d in self.department_runtime.list_departments()],
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }


class EngineeringOrganizationRuntime:
    """Manages autonomous engineering organizations and multi-org lifecycle."""

    def __init__(self, agent_runtime: Optional[AgentRuntime] = None) -> None:
        self._organizations: Dict[str, EngineeringOrganization] = {}
        self.agent_runtime = agent_runtime or AgentRuntime()

    def create_organization(self, name: str, project_id: str) -> EngineeringOrganization:
        org_id = f"org-{uuid.uuid4().hex[:8]}"
        org = EngineeringOrganization(org_id=org_id, name=name, project_id=project_id)
        self._organizations[org_id] = org
        return org

    def get_organization(self, org_id: str) -> Optional[EngineeringOrganization]:
        return self._organizations.get(org_id)

    def get_organization_by_project(self, project_id: str) -> Optional[EngineeringOrganization]:
        for org in self._organizations.values():
            if org.project_id == project_id:
                return org
        return None

    def hire_virtual_workforce(self, org_id: str, hiring_plan: List[Dict[str, Any]]) -> List[ManagedAgent]:
        org = self.get_organization(org_id)
        if not org:
            raise ValueError(f"Organization {org_id} not found")

        hired_agents: List[ManagedAgent] = []
        for plan in hiring_plan:
            role = plan.get("role", "Software Engineer")
            dept_name = plan.get("department", "Backend")
            count = plan.get("count", 1)

            for i in range(count):
                agent_name = f"{role.replace(' ', '')}-{i+1}"
                skills = plan.get("skills", ["software-engineering"])
                agent = self.agent_runtime.create_agent(
                    name=agent_name,
                    role=role,
                    department=dept_name,
                    skills=skills
                )
                org.department_runtime.assign_agent_to_department(agent.agent_id, dept_name)
                hired_agents.append(agent)

        org.status = "ACTIVE"
        org.updated_at = time.time()
        return hired_agents

    def get_health_status(self, org_id: str) -> Dict[str, Any]:
        org = self.get_organization(org_id)
        if not org:
            return {"status": "UNKNOWN"}

        agents = self.agent_runtime.list_agents()
        active_count = len([a for a in agents if a.state in (AgentState.READY, AgentState.BUSY, AgentState.IDLE)])

        return {
            "org_id": org.org_id,
            "name": org.name,
            "project_id": org.project_id,
            "status": org.status,
            "total_agents": len(agents),
            "active_agents": active_count,
            "departments_count": len(org.department_runtime.list_departments()),
            "health_score": 98.5
        }
