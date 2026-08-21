import uuid
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from .team_manager import TeamManager

@dataclass
class DelegatedSubtask:
    subtask_id: str
    parent_task_id: str
    assigned_agent_id: str
    description: str
    status: str = "PENDING"
    result: Optional[Dict[str, Any]] = None

class TaskDelegator:
    """
    Decomposes complex engineering tasks into subtasks and delegates them across team members.
    """
    def __init__(self, team_manager: Optional[TeamManager] = None):
        self.team_manager = team_manager or TeamManager()
        self._subtasks: Dict[str, DelegatedSubtask] = {}

    def split_task(self, parent_task_id: str, task_description: str) -> List[Dict[str, Any]]:
        """
        Standard task decomposition heuristic based on software engineering pipeline phases.
        """
        return [
            {"name": "architecture_spec", "role_type": "ARCHITECT", "description": f"Design architecture for: '{task_description}'"},
            {"name": "backend_api", "role_type": "IMPLEMENTER", "description": f"Implement backend for: '{task_description}'"},
            {"name": "database_schema", "role_type": "OPTIMIZER", "description": f"Design database schema for: '{task_description}'"},
            {"name": "quality_assurance", "role_type": "TESTER", "description": f"Test implementation for: '{task_description}'"}
        ]

    def delegate_task(
        self,
        parent_task_id: str,
        team_id: str,
        task_description: str
    ) -> List[DelegatedSubtask]:
        team = self.team_manager.get_team(team_id)
        if not team or not team.members:
            raise ValueError(f"Team '{team_id}' not found or has no active members")

        subtask_specs = self.split_task(parent_task_id, task_description)
        created_subtasks = []

        member_ids = list(team.members.keys())
        for idx, spec in enumerate(subtask_specs):
            assigned_agent = member_ids[idx % len(member_ids)]
            st_id = f"sub_{uuid.uuid4().hex[:8]}"

            st = DelegatedSubtask(
                subtask_id=st_id,
                parent_task_id=parent_task_id,
                assigned_agent_id=assigned_agent,
                description=spec["description"]
            )
            self._subtasks[st_id] = st
            created_subtasks.append(st)

        return created_subtasks

    def update_subtask(self, subtask_id: str, status: str, result: Optional[Dict[str, Any]] = None) -> bool:
        st = self._subtasks.get(subtask_id)
        if st:
            st.status = status
            if result:
                st.result = result
            return True
        return False
