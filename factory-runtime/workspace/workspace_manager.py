# factory-runtime/workspace/workspace_manager.py
"""Project Workspace Manager - Isolated Directory Provisioning & Asset Layout."""

from __future__ import annotations
import os
import json
import time
from typing import Dict, List, Any, Optional
from pathlib import Path
from dataclasses import dataclass, field
from tools.fs_tool import FileSystemTool
from tools.git_tool import GitTool
from tools.terminal_tool import TerminalTool


@dataclass
class ProjectWorkspace:
    project_id: str
    root_path: str
    src_path: str
    artifacts_path: str
    logs_path: str
    history_path: str
    fs: FileSystemTool
    git: GitTool
    terminal: TerminalTool
    created_at: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "project_id": self.project_id,
            "root_path": self.root_path,
            "src_path": self.src_path,
            "artifacts_path": self.artifacts_path,
            "logs_path": self.logs_path,
            "history_path": self.history_path,
            "created_at": self.created_at
        }


class ProjectWorkspaceManager:
    """Provisions and manages isolated project workspaces with standard folder structures and tool bindings."""

    def __init__(self, base_workspaces_dir: Optional[str] = None) -> None:
        if not base_workspaces_dir:
            base_dir = Path(__file__).resolve().parent.parent.parent / "factory-engineering" / "data" / "workspaces"
            base_dir.mkdir(parents=True, exist_ok=True)
            base_workspaces_dir = str(base_dir)

        self.base_workspaces_dir = Path(base_workspaces_dir).resolve()

    def get_or_create_workspace(self, project_id: str) -> ProjectWorkspace:
        p_dir = self.base_workspaces_dir / project_id
        src_dir = p_dir / "src"
        art_dir = p_dir / "artifacts"
        logs_dir = p_dir / "logs"
        hist_dir = p_dir / "history"

        for d in [p_dir, src_dir, art_dir, logs_dir, hist_dir]:
            d.mkdir(parents=True, exist_ok=True)

        fs = FileSystemTool(root_dir=str(p_dir))
        git = GitTool(repo_dir=str(p_dir))
        terminal = TerminalTool(cwd=str(p_dir))

        ws = ProjectWorkspace(
            project_id=project_id,
            root_path=str(p_dir),
            src_path=str(src_dir),
            artifacts_path=str(art_dir),
            logs_path=str(logs_dir),
            history_path=str(hist_dir),
            fs=fs,
            git=git,
            terminal=terminal
        )

        # Log workspace creation history
        hist_file = hist_dir / "execution_history.json"
        if not hist_file.exists():
            hist_file.write_text(json.dumps([{"event": "WORKSPACE_CREATED", "timestamp": time.time()}]), encoding="utf-8")

        return ws
