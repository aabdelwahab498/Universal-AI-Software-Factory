"""
Workspace Snapshot System (v1.0.0)
Captures in-memory backup snapshots of workspace files before modification, enabling full state restoration.
"""

from __future__ import annotations
import threading
from pathlib import Path
from typing import Dict, Any, List, Optional
from mobile_factory.execution.models import FileSnapshot


class SnapshotRegistry:
    """Thread-safe registry storing FileSnapshot records."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._snapshots: Dict[str, FileSnapshot] = {}

    def add_snapshot(self, snapshot: FileSnapshot) -> None:
        """Stores a FileSnapshot in registry."""
        with self._lock:
            self._snapshots[snapshot.file_path] = snapshot

    def get_snapshot(self, file_path: str) -> Optional[FileSnapshot]:
        """Retrieves a FileSnapshot by file path."""
        with self._lock:
            return self._snapshots.get(file_path)

    def list_snapshots(self) -> List[FileSnapshot]:
        """Returns list of all stored snapshots."""
        with self._lock:
            return list(self._snapshots.values())

    def clear(self) -> None:
        """Clears stored snapshots."""
        with self._lock:
            self._snapshots.clear()


class WorkspaceSnapshotManager:
    """Snapshot manager capturing pre-transformation workspace files."""

    def __init__(self) -> None:
        self.registry = SnapshotRegistry()

    def capture_snapshot(self, workspace_root: Path, file_paths: List[str]) -> List[FileSnapshot]:
        """
        Captures pre-transformation content and SHA256 hashes for all target file paths.

        Returns:
            List of captured FileSnapshot objects.
        """
        captured: List[FileSnapshot] = []

        for rel_path in file_paths:
            full_path = workspace_root / rel_path
            content = ""
            if full_path.exists():
                try:
                    content = full_path.read_text(encoding="utf-8")
                except Exception:
                    pass

            snapshot = FileSnapshot(file_path=rel_path, original_content=content)
            self.registry.add_snapshot(snapshot)
            captured.append(snapshot)

        return captured

    def restore_workspace(self, workspace_root: Path, snapshots: List[FileSnapshot]) -> List[str]:
        """
        Restores workspace files to pre-transformation state using captured snapshots.

        Returns:
            List of restored file path strings.
        """
        restored: List[str] = []

        for snap in snapshots:
            target_path = workspace_root / snap.file_path
            if snap.original_content == "":
                # File was newly created during transformation; remove it
                if target_path.exists():
                    try:
                        target_path.unlink()
                        restored.append(snap.file_path)
                    except Exception:
                        pass
            else:
                # Restore original content
                try:
                    target_path.parent.mkdir(parents=True, exist_ok=True)
                    target_path.write_text(snap.original_content, encoding="utf-8")
                    restored.append(snap.file_path)
                except Exception:
                    pass

        return restored
