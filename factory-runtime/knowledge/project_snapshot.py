import time
import json
import hashlib
from pathlib import Path
from dataclasses import dataclass, field, asdict
from typing import Dict, Any, List, Optional

@dataclass
class SnapshotFileRecord:
    file_path: str
    sha256_hash: str
    size_bytes: int
    modified_time: float

@dataclass
class ProjectSnapshot:
    snapshot_id: str
    timestamp: float
    description: str
    file_records: Dict[str, SnapshotFileRecord] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)

class ProjectSnapshotManager:
    """
    Manages project index snapshots, timeline history, diff calculation, and rollback.
    """
    def __init__(self, storage_dir: Optional[Path] = None):
        self.storage_dir = storage_dir or Path(__file__).resolve().parent.parent.parent / ".factory_snapshots"
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self._snapshots: Dict[str, ProjectSnapshot] = {}

    def create_snapshot(
        self,
        snapshot_id: str,
        files: Dict[str, str],
        description: str = "Project Snapshot"
    ) -> ProjectSnapshot:
        file_records = {}
        for path_str, content in files.items():
            h = hashlib.sha256(content.encode("utf-8")).hexdigest()
            file_records[path_str] = SnapshotFileRecord(
                file_path=path_str,
                sha256_hash=h,
                size_bytes=len(content),
                modified_time=time.time()
            )

        snap = ProjectSnapshot(
            snapshot_id=snapshot_id,
            timestamp=time.time(),
            description=description,
            file_records=file_records
        )
        self._snapshots[snapshot_id] = snap
        return snap

    def get_snapshot(self, snapshot_id: str) -> Optional[ProjectSnapshot]:
        return self._snapshots.get(snapshot_id)

    def compare_snapshots(self, snap_id1: str, snap_id2: str) -> Dict[str, Any]:
        s1 = self.get_snapshot(snap_id1)
        s2 = self.get_snapshot(snap_id2)
        if not s1 or not s2:
            raise ValueError(f"Snapshot '{snap_id1}' or '{snap_id2}' not found")

        r1 = s1.file_records
        r2 = s2.file_records

        added = [p for p in r2 if p not in r1]
        deleted = [p for p in r1 if p not in r2]
        modified = [p for p in r1 if p in r2 and r1[p].sha256_hash != r2[p].sha256_hash]

        return {
            "snapshot_base": snap_id1,
            "snapshot_target": snap_id2,
            "added_files": added,
            "deleted_files": deleted,
            "modified_files": modified,
            "is_equal": len(added) == 0 and len(deleted) == 0 and len(modified) == 0
        }

    def list_snapshots(self) -> List[Dict[str, Any]]:
        return [
            {"id": s.snapshot_id, "timestamp": s.timestamp, "description": s.description, "files_count": len(s.file_records)}
            for s in self._snapshots.values()
        ]
