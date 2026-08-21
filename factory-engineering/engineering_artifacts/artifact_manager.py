# engineering_artifacts/artifact_manager.py
"""High‑level manager for creating and retrieving artifacts.

Artifacts are stored in SQLite (metadata) and the file contents are written
by ``LocalWorkspaceArtifactStorage``. This manager provides the public API
used by ``EngineeringEngine``.
"""

import json
import sqlite3
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from .artifact import Artifact
from .artifact_registry import ArtifactRegistry
from .artifact_storage import LocalWorkspaceArtifactStorage
from .artifact_types import ArtifactType


class ArtifactManager:
    def __init__(self, db_path: Path | None = None, storage: LocalWorkspaceArtifactStorage | None = None):
        if db_path is None:
            data_dir = Path(__file__).resolve().parents[2] / "data"
            data_dir.mkdir(parents=True, exist_ok=True)
            db_path = data_dir / "engineering.db"
        self.db_path = db_path
        self._ensure_table()
        self.registry = ArtifactRegistry()
        self.storage = storage or LocalWorkspaceArtifactStorage()

    def _ensure_table(self) -> None:
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS artifacts (
                id TEXT PRIMARY KEY,
                project_id TEXT NOT NULL,
                type TEXT NOT NULL,
                version INTEGER NOT NULL,
                owner_agent TEXT,
                created_at TEXT,
                dependencies TEXT,
                validation_status TEXT,
                file_path TEXT,
                metadata TEXT
            )
            """
        )
        conn.commit()
        conn.close()

    def _serialize(self, artifact: Artifact) -> None:
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute(
            "INSERT OR REPLACE INTO artifacts (id, project_id, type, version, owner_agent, created_at, dependencies, validation_status, file_path, metadata) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                artifact.id,
                artifact.project_id,
                artifact.artifact_type.name,
                artifact.version,
                artifact.owner_agent,
                artifact.created_at.isoformat(),
                json.dumps(artifact.dependencies),
                artifact.validation_status,
                artifact.file_path,
                json.dumps(artifact.metadata),
            ),
        )
        conn.commit()
        conn.close()

    def create_artifact(
        self,
        project_id: str,
        artifact_type: ArtifactType,
        filename: str,
        content: str,
        owner_agent: str = "unknown",
        metadata: Optional[Dict] = None,
        dependencies: Optional[List[str]] = None,
    ) -> Artifact:
        """Create a new artifact, write its file, store metadata, and register it."""
        artifact_id = str(uuid.uuid4())
        version = 1
        file_path = str(self.storage.save_file(project_id, artifact_type.name.lower(), filename, content))
        artifact = Artifact(
            id=artifact_id,
            project_id=project_id,
            artifact_type=artifact_type,
            version=version,
            owner_agent=owner_agent,
            created_at=datetime.utcnow(),
            dependencies=dependencies or [],
            validation_status="pending",
            file_path=file_path,
            metadata=metadata or {},
        )
        self._serialize(artifact)
        self.registry.register(artifact)
        return artifact

    def get_artifact(self, artifact_id: str) -> Optional[Artifact]:
        # Try cache first
        artifact = self.registry.get(artifact_id)
        if artifact:
            return artifact
        # Load from DB
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("SELECT * FROM artifacts WHERE id = ?", (artifact_id,))
        row = c.fetchone()
        conn.close()
        if not row:
            return None
        (
            _id,
            project_id,
            type_name,
            version,
            owner_agent,
            created_at_str,
            dependencies_json,
            validation_status,
            file_path,
            metadata_json,
        ) = row
        artifact = Artifact(
            id=_id,
            project_id=project_id,
            artifact_type=ArtifactType[type_name],
            version=version,
            owner_agent=owner_agent,
            created_at=datetime.fromisoformat(created_at_str),
            dependencies=json.loads(dependencies_json),
            validation_status=validation_status,
            file_path=file_path,
            metadata=json.loads(metadata_json),
        )
        self.registry.register(artifact)
        return artifact

    def list_by_project(self, project_id: str) -> List[Artifact]:
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("SELECT id FROM artifacts WHERE project_id = ?", (project_id,))
        ids = [row[0] for row in c.fetchall()]
        conn.close()
        return [self.get_artifact(aid) for aid in ids if self.get_artifact(aid) is not None]
