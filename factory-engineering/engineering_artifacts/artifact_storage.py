# engineering_artifacts/artifact_storage.py
"""Local workspace storage for artifact files.

Artifacts are saved under a per‑project directory inside ``factory-workspace``.
The directory structure mirrors the artifact type hierarchy.
"""

import os
from pathlib import Path
from typing import Optional


class LocalWorkspaceArtifactStorage:
    def __init__(self, workspace_root: Optional[Path] = None):
        if workspace_root is None:
            # Default workspace root at repository level
            workspace_root = Path(__file__).resolve().parents[3] / "factory-workspace"
        self.root = workspace_root
        self.root.mkdir(parents=True, exist_ok=True)

    def _project_dir(self, project_id: str) -> Path:
        return self.root / "projects" / project_id / "artifacts"

    def _artifact_path(self, project_id: str, artifact_type: str, filename: str) -> Path:
        return self._project_dir(project_id) / artifact_type / filename

    def save_file(self, project_id: str, artifact_type: str, filename: str, content: str) -> Path:
        """Write ``content`` to the appropriate artifact file and return its path."""
        artifact_path = self._artifact_path(project_id, artifact_type, filename)
        artifact_path.parent.mkdir(parents=True, exist_ok=True)
        with artifact_path.open("w", encoding="utf-8") as f:
            f.write(content)
        return artifact_path

    def load_file(self, project_id: str, artifact_type: str, filename: str) -> Optional[str]:
        """Read the artifact file content if it exists, otherwise return ``None``."""
        artifact_path = self._artifact_path(project_id, artifact_type, filename)
        if not artifact_path.is_file():
            return None
        with artifact_path.open("r", encoding="utf-8") as f:
            return f.read()
