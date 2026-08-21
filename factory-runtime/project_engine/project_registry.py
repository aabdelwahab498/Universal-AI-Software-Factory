import time
import uuid
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from .project_state import ProjectState, ProjectStateValidator

@dataclass
class ProjectMetadata:
    project_id: str
    name: str
    version: str = "0.1.0"
    state: ProjectState = ProjectState.CREATED
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)
    config: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "project_id": self.project_id,
            "name": self.name,
            "version": self.version,
            "state": self.state.value if isinstance(self.state, ProjectState) else self.state,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "config": self.config
        }

class ProjectRegistry:
    """
    Dynamic registry managing active software projects, versions, metadata, and state transitions.
    """
    def __init__(self):
        self._projects: Dict[str, ProjectMetadata] = {}

    def register_project(self, name: str, version: str = "0.1.0", config: Optional[Dict[str, Any]] = None) -> ProjectMetadata:
        pid = f"prj_{uuid.uuid4().hex[:8]}"
        meta = ProjectMetadata(
            project_id=pid,
            name=name,
            version=version,
            config=config or {}
        )
        self._projects[pid] = meta
        return meta

    def get_project(self, project_id: str) -> Optional[ProjectMetadata]:
        return self._projects.get(project_id)

    def update_state(self, project_id: str, new_state: ProjectState) -> bool:
        meta = self._projects.get(project_id)
        if not meta:
            return False
        if ProjectStateValidator.can_transition(meta.state, new_state):
            meta.state = new_state
            meta.updated_at = time.time()
            return True
        return False

    def list_projects(self) -> List[ProjectMetadata]:
        return list(self._projects.values())
