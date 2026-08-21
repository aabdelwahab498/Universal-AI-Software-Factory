"""
Rollback Engine (v1.0.0)
Executes automatic workspace restoration when compilation fails or ValidationGate returns BLOCKED.
"""

from __future__ import annotations
from pathlib import Path
from typing import List, Optional
from mobile_factory.execution.models import RollbackResult, FileSnapshot
from mobile_factory.execution.snapshot_manager import WorkspaceSnapshotManager


class RollbackExecutor:
    """Executor handling automatic workspace file restoration."""

    def __init__(self, snapshot_manager: Optional[WorkspaceSnapshotManager] = None) -> None:
        self.snapshot_manager = snapshot_manager or WorkspaceSnapshotManager()

    def execute_rollback(
        self,
        workspace_root: Path,
        snapshots: List[FileSnapshot]
    ) -> RollbackResult:
        """Restores workspace files using snapshots and returns RollbackResult."""
        errors: List[str] = []
        restored: List[str] = []

        try:
            restored = self.snapshot_manager.restore_workspace(workspace_root, snapshots)
            success = True
        except Exception as e:
            success = False
            errors.append(f"Rollback exception: {e}")

        return RollbackResult(
            success=success,
            restored_files=restored,
            errors=errors
        )
