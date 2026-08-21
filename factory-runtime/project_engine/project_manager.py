from pathlib import Path
from typing import Dict, Any, List, Optional
from .project_registry import ProjectRegistry, ProjectMetadata
from .project_state import ProjectState

class ProjectManager:
    """
    Manages physical project directories, structure initialization, and project registry integration.
    """
    def __init__(self, workspace_root: Optional[Path] = None, registry: Optional[ProjectRegistry] = None):
        self.workspace_root = workspace_root or Path(__file__).resolve().parent.parent.parent
        self.projects_dir = self.workspace_root / "projects"
        self.registry = registry or ProjectRegistry()

    def create_project(self, name: str, domain_type: str = "web_enterprise") -> ProjectMetadata:
        meta = self.registry.register_project(name=name, config={"domain_type": domain_type})

        # Ensure project directory exists
        prj_dir = self.projects_dir / meta.project_id
        prj_dir.mkdir(parents=True, exist_ok=True)
        (prj_dir / "src").mkdir(exist_ok=True)
        (prj_dir / "docs").mkdir(exist_ok=True)
        (prj_dir / "tests").mkdir(exist_ok=True)

        return meta

    def get_project_dir(self, project_id: str) -> Path:
        return self.projects_dir / project_id
