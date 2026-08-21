"""
Project Memory (v1.0.0)
Persists and indexes historical project telemetry across architecture, bugs, repairs,
performance, cost, security, business, governance, and deployment specs.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.knowledge_engine.models import ProjectKnowledge


class ProjectMemory:
    """
    Long-term memory storage for completed software projects.
    """

    def __init__(self) -> None:
        self.projects: Dict[str, ProjectKnowledge] = {}

    def store_project(self, project: ProjectKnowledge) -> None:
        self.projects[project.project_id] = project

    def get_project(self, project_id: str) -> Optional[ProjectKnowledge]:
        return self.projects.get(project_id)

    def find_projects_by_domain(self, domain: str) -> List[ProjectKnowledge]:
        return [p for p in self.projects.values() if p.domain.lower() == domain.lower()]

    def list_all_projects(self) -> List[ProjectKnowledge]:
        return list(self.projects.values())
