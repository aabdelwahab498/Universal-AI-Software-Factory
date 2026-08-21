"""
Workspace Session (v0.14.0)
State container and persistence manager for active user sessions.
"""

import json
import time
import uuid
from pathlib import Path
from typing import Dict, Any, List, Optional


class WorkspaceSession:
    """
    Encapsulates persistent IDE session data including opened files, active project,
    layout states, and navigation history.
    """

    def __init__(
        self,
        session_id: Optional[str] = None,
        workspace_path: Optional[str] = None,
        active_project: Optional[str] = None
    ):
        self.session_id: str = session_id or str(uuid.uuid4())
        self.workspace_path: Optional[str] = workspace_path
        self.active_project: Optional[str] = active_project
        self.created_at: float = time.time()
        self.updated_at: float = time.time()
        self.opened_files: List[str] = []
        self.active_tab: Optional[str] = None
        self.layout_preset: str = "Default"
        self.panel_states: Dict[str, bool] = {
            "left_sidebar": True,
            "right_sidebar": True,
            "bottom_panel": True,
            "main_editor": True
        }
        self.recent_projects: List[str] = []
        self.session_metadata: Dict[str, Any] = {}

    def touch(self):
        """Updates session modified timestamp."""
        self.updated_at = time.time()

    def add_opened_file(self, file_path: str):
        """Adds a file to opened files list if not already present."""
        if file_path not in self.opened_files:
            self.opened_files.append(file_path)
        self.active_tab = file_path
        self.touch()

    def close_file(self, file_path: str):
        """Removes a file from opened files list."""
        if file_path in self.opened_files:
            self.opened_files.remove(file_path)
            if self.active_tab == file_path:
                self.active_tab = self.opened_files[-1] if self.opened_files else None
        self.touch()

    def set_active_project(self, project_name: str):
        """Sets active project and updates recent projects."""
        self.active_project = project_name
        if project_name not in self.recent_projects:
            self.recent_projects.insert(0, project_name)
        else:
            self.recent_projects.remove(project_name)
            self.recent_projects.insert(0, project_name)
        self.touch()

    def to_dict(self) -> Dict[str, Any]:
        """Serializes session to dictionary."""
        return {
            "session_id": self.session_id,
            "workspace_path": self.workspace_path,
            "active_project": self.active_project,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "opened_files": self.opened_files,
            "active_tab": self.active_tab,
            "layout_preset": self.layout_preset,
            "panel_states": self.panel_states,
            "recent_projects": self.recent_projects,
            "session_metadata": self.session_metadata
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "WorkspaceSession":
        """Instantiates WorkspaceSession from dictionary."""
        session = cls(
            session_id=data.get("session_id"),
            workspace_path=data.get("workspace_path"),
            active_project=data.get("active_project")
        )
        session.created_at = data.get("created_at", time.time())
        session.updated_at = data.get("updated_at", time.time())
        session.opened_files = data.get("opened_files", [])
        session.active_tab = data.get("active_tab")
        session.layout_preset = data.get("layout_preset", "Default")
        session.panel_states = data.get("panel_states", session.panel_states)
        session.recent_projects = data.get("recent_projects", [])
        session.session_metadata = data.get("session_metadata", {})
        return session

    def save_to_disk(self, file_path: Path) -> bool:
        """Saves session JSON file to disk."""
        try:
            self.touch()
            file_path.parent.mkdir(parents=True, exist_ok=True)
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(self.to_dict(), f, indent=2)
            return True
        except Exception:
            return False

    @classmethod
    def load_from_disk(cls, file_path: Path) -> Optional["WorkspaceSession"]:
        """Loads WorkspaceSession from JSON file on disk."""
        if not file_path.exists():
            return None
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return cls.from_dict(data)
        except Exception:
            return None
