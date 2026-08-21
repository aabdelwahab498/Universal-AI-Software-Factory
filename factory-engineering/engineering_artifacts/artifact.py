# engineering_artifacts/artifact.py
"""Artifact model for the Autonomous Engineering Engine.

Each generated item (document, code file, configuration, etc.) is represented
as an ``Artifact`` with associated metadata stored in SQLite and a real file
on the filesystem.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional

from .artifact_types import ArtifactType


@dataclass
class Artifact:
    id: str
    project_id: str
    artifact_type: ArtifactType
    version: int = 1
    owner_agent: str = "unknown"
    created_at: datetime = field(default_factory=datetime.utcnow)
    dependencies: List[str] = field(default_factory=list)
    validation_status: str = "pending"
    file_path: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
