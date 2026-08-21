# factory-runtime/artifacts/artifact_tracker.py
"""Artifact Versioning & Tracking Subsystem - Versioned Asset Store & Change Records."""

from __future__ import annotations
import uuid
import time
import json
from typing import Dict, List, Any, Optional
from pathlib import Path
from dataclasses import dataclass, field


@dataclass
class VersionedArtifact:
    artifact_id: str
    project_id: str
    relative_path: str
    artifact_type: str  # CODE, CONFIG, TEST, REPORT, LOG
    version: int
    content_hash: str
    created_at: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "artifact_id": self.artifact_id,
            "project_id": self.project_id,
            "relative_path": self.relative_path,
            "artifact_type": self.artifact_type,
            "version": self.version,
            "content_hash": self.content_hash,
            "created_at": self.created_at
        }


class ArtifactTracker:
    """Tracks versioned build outputs, code files, and test reports for project workspaces."""

    def __init__(self, artifacts_dir: str) -> None:
        self.artifacts_dir = Path(artifacts_dir).resolve()
        self.artifacts_dir.mkdir(parents=True, exist_ok=True)
        self.registry_file = self.artifacts_dir / "artifact_index.json"
        self._init_registry()

    def _init_registry(self) -> None:
        if not self.registry_file.exists():
            self.registry_file.write_text(json.dumps({}), encoding="utf-8")

    def register_artifact(
        self,
        project_id: str,
        relative_path: str,
        content: str,
        artifact_type: str = "CODE"
    ) -> VersionedArtifact:
        data = json.loads(self.registry_file.read_text(encoding="utf-8"))

        existing = [a for a in data.values() if a["project_id"] == project_id and a["relative_path"] == relative_path]
        next_ver = (max(a["version"] for a in existing) + 1) if existing else 1

        import hashlib
        c_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()[:10]
        art_id = f"art-{uuid.uuid4().hex[:8]}"

        artifact = VersionedArtifact(
            artifact_id=art_id,
            project_id=project_id,
            relative_path=relative_path,
            artifact_type=artifact_type.upper(),
            version=next_ver,
            content_hash=c_hash
        )

        data[art_id] = artifact.to_dict()
        self.registry_file.write_text(json.dumps(data, indent=2), encoding="utf-8")

        # Save artifact file inside artifacts directory
        target_file = self.artifacts_dir / f"v{next_ver}_{Path(relative_path).name}"
        target_file.write_text(content, encoding="utf-8")

        return artifact

    def get_artifacts_for_project(self, project_id: str) -> List[VersionedArtifact]:
        data = json.loads(self.registry_file.read_text(encoding="utf-8"))
        results: List[VersionedArtifact] = []
        for a in data.values():
            if a["project_id"] == project_id:
                results.append(VersionedArtifact(
                    artifact_id=a["artifact_id"],
                    project_id=a["project_id"],
                    relative_path=a["relative_path"],
                    artifact_type=a["artifact_type"],
                    version=a["version"],
                    content_hash=a["content_hash"],
                    created_at=a["created_at"]
                ))
        return results
