import time
import uuid
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

@dataclass
class ProjectArtifact:
    artifact_id: str
    name: str
    artifact_type: str  # document, diagram, source_code, db_schema, api_def, deployment
    version: int = 1
    content: str = ""
    history: List[Dict[str, Any]] = field(default_factory=list)
    updated_at: float = field(default_factory=time.time)

class ArtifactManager:
    """
    Manages project artifacts, version tracking, diff comparisons, and rollback capabilities.
    """
    def __init__(self):
        self._artifacts: Dict[str, ProjectArtifact] = {}

    def create_artifact(self, name: str, artifact_type: str, content: str) -> ProjectArtifact:
        art_id = f"art_{uuid.uuid4().hex[:8]}"
        art = ProjectArtifact(
            artifact_id=art_id,
            name=name,
            artifact_type=artifact_type,
            version=1,
            content=content,
            history=[{"version": 1, "content": content, "timestamp": time.time()}]
        )
        self._artifacts[art_id] = art
        return art

    def update_artifact(self, artifact_id: str, new_content: str) -> Optional[ProjectArtifact]:
        art = self._artifacts.get(artifact_id)
        if not art:
            return None

        art.version += 1
        art.content = new_content
        art.updated_at = time.time()
        art.history.append({"version": art.version, "content": new_content, "timestamp": art.updated_at})
        return art

    def rollback_artifact(self, artifact_id: str, target_version: int) -> Optional[ProjectArtifact]:
        art = self._artifacts.get(artifact_id)
        if not art:
            return None

        for entry in art.history:
            if entry["version"] == target_version:
                return self.update_artifact(artifact_id, entry["content"])
        return None

    def get_artifact(self, artifact_id: str) -> Optional[ProjectArtifact]:
        return self._artifacts.get(artifact_id)

    def list_artifacts(self) -> List[ProjectArtifact]:
        return list(self._artifacts.values())
