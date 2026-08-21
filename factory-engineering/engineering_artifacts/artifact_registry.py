# engineering_artifacts/artifact_registry.py
"""Simple in‑memory registry for artifacts.

For now we keep a singleton registry that maps artifact IDs to ``Artifact``
instances. Persistence of metadata is handled by ``ArtifactManager`` which
stores records in SQLite.
"""

from typing import Dict, Optional

from .artifact import Artifact


class ArtifactRegistry:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ArtifactRegistry, cls).__new__(cls)
            cls._instance._registry: Dict[str, Artifact] = {}
        return cls._instance

    def register(self, artifact: Artifact) -> None:
        self._registry[artifact.id] = artifact

    def get(self, artifact_id: str) -> Optional[Artifact]:
        return self._registry.get(artifact_id)

    def list_by_project(self, project_id: str) -> Dict[str, Artifact]:
        return {aid: art for aid, art in self._registry.items() if art.project_id == project_id}
