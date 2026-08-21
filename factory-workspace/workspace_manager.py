"""
Workspace Manager (v0.14.0)
Core orchestrator for opening/closing workspaces, switching active projects,
restoring sessions, and tracking workspace metadata.
"""

from pathlib import Path
from typing import Dict, Any, List, Optional
import time

try:
    from .workspace_api import WorkspaceAPI
    from .workspace_session import WorkspaceSession
except ImportError:
    from workspace_api import WorkspaceAPI
    from workspace_session import WorkspaceSession


class WorkspaceManager:
    """
    Manages workspace lifecycle, project contexts, sessions, and workspace metadata.
    Uses WorkspaceAPI exclusively to communicate with the Control Plane.
    """

    def __init__(
        self,
        workspace_root: Optional[Path] = None,
        api: Optional[WorkspaceAPI] = None
    ):
        self.workspace_root: Path = workspace_root or Path(__file__).resolve().parent.parent
        self.api: WorkspaceAPI = api or WorkspaceAPI(workspace_root=self.workspace_root)
        self.current_workspace_path: Optional[Path] = self.workspace_root
        self.active_session: WorkspaceSession = WorkspaceSession(
            workspace_path=str(self.workspace_root)
        )
        self.recent_workspaces: List[Dict[str, Any]] = []
        self._is_open: bool = False
        
        # Default session persistence location
        self.session_file_path: Path = self.workspace_root / ".factory_workspace_session.json"

    def open_workspace(self, workspace_path: Optional[Path] = None) -> WorkspaceSession:
        """Opens a workspace directory and boots the control plane via WorkspaceAPI."""
        target_path = workspace_path or self.workspace_root
        self.current_workspace_path = target_path.resolve()
        
        # Initialize or restore session
        session_file = target_path / ".factory_workspace_session.json"
        restored = WorkspaceSession.load_from_disk(session_file)
        if restored:
            self.active_session = restored
            self.active_session.workspace_path = str(self.current_workspace_path)
        else:
            self.active_session = WorkspaceSession(workspace_path=str(self.current_workspace_path))

        # Track recent workspace
        self._record_recent_workspace(str(self.current_workspace_path))
        
        # Boot ControlPlane via WorkspaceAPI
        self.api.boot()
        self._is_open = True
        
        # Persist session state
        self.active_session.save_to_disk(session_file)
        return self.active_session

    def close_workspace(self) -> bool:
        """Closes active workspace session and shuts down control plane via WorkspaceAPI."""
        if not self._is_open:
            return True

        if self.current_workspace_path:
            session_file = self.current_workspace_path / ".factory_workspace_session.json"
            self.active_session.save_to_disk(session_file)

        success = self.api.shutdown()
        self._is_open = False
        return success

    def switch_project(self, project_name: str) -> Dict[str, Any]:
        """Switches current active project within the open workspace."""
        self.active_session.set_active_project(project_name)
        if self.current_workspace_path:
            session_file = self.current_workspace_path / ".factory_workspace_session.json"
            self.active_session.save_to_disk(session_file)

        return {
            "status": "switched",
            "project_name": project_name,
            "session_id": self.active_session.session_id,
            "timestamp": time.time()
        }

    def restore_previous_session(self, session_file: Optional[Path] = None) -> WorkspaceSession:
        """Restores session from a specified file path or default workspace path."""
        target = session_file or self.session_file_path
        session = WorkspaceSession.load_from_disk(target)
        if session:
            self.active_session = session
            if session.workspace_path:
                self.current_workspace_path = Path(session.workspace_path)
        return self.active_session

    def get_recent_workspaces(self) -> List[Dict[str, Any]]:
        """Returns list of recently accessed workspace entries."""
        return self.recent_workspaces

    def get_workspace_metadata(self) -> Dict[str, Any]:
        """Returns comprehensive workspace metadata."""
        system_overview = self.api.get_system_overview()
        return {
            "is_open": self._is_open,
            "workspace_path": str(self.current_workspace_path) if self.current_workspace_path else None,
            "session_id": self.active_session.session_id,
            "active_project": self.active_session.active_project,
            "opened_files_count": len(self.active_session.opened_files),
            "recent_projects": self.active_session.recent_projects,
            "system_state": system_overview.get("system_state"),
            "health_score": system_overview.get("overall_health_score"),
            "timestamp": time.time()
        }

    def _record_recent_workspace(self, path_str: str):
        """Helper to maintain recent workspaces list."""
        entry = {
            "path": path_str,
            "name": Path(path_str).name,
            "last_accessed": time.time()
        }
        self.recent_workspaces = [w for w in self.recent_workspaces if w["path"] != path_str]
        self.recent_workspaces.insert(0, entry)
