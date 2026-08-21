"""
Artifact Registry & Manifest Manager (v1.0.0)
Tracks generated files across factories with duplicate path checking,
secret redaction/rejection, and deterministic manifest serialization.
"""

from __future__ import annotations
import json
import os
import re
from dataclasses import dataclass
from typing import Dict, Any, List, Optional
from .errors import ArtifactConflictError, SecurityViolationError

SECRET_PATTERNS = [
    re.compile(r"Bearer\s+[A-Za-z0-9\-\._~\+\/]{16,}", re.IGNORECASE),
    re.compile(r"sk-[A-Za-z0-9]{20,}", re.IGNORECASE),
    re.compile(r"eyJ[A-Za-z0-9\-_=]+\.eyJ[A-Za-z0-9\-_=]+\.[A-Za-z0-9\-_=]+"),
    re.compile(r"password\s*=\s*['\"][^\s'\";]{8,}['\"]", re.IGNORECASE),
    re.compile(r"postgres(?:ql)?://[^:]+:[^@]+@", re.IGNORECASE),
    re.compile(r"Server\s*=.*Password\s*=\s*[^;]+", re.IGNORECASE),
    re.compile(r"-----BEGIN\s+(?:RSA\s+)?PRIVATE\s+KEY-----", re.IGNORECASE),
]


@dataclass
class RegisteredArtifact:
    """Represents an audited artifact in the registry."""
    path: str
    content: str
    file_type: str
    platform: str
    source_factory: str
    line_count: int = 0

    def __post_init__(self):
        if not self.line_count:
            self.line_count = len(self.content.splitlines()) if self.content else 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "file_type": self.file_type,
            "line_count": self.line_count,
            "path": self.path,
            "platform": self.platform,
            "source_factory": self.source_factory,
        }


class ArtifactRegistry:
    """Central registry tracking generated files with transaction & secret security controls."""

    def __init__(self, target_dir: Optional[str] = None):
        self.target_dir = target_dir
        self._artifacts: Dict[str, RegisteredArtifact] = {}
        self._written_files: List[str] = []

    def register_artifact(
        self,
        path: str,
        content: str,
        file_type: str,
        platform: str,
        source_factory: str
    ) -> RegisteredArtifact:
        """Registers a generated artifact after duplicate and secret audit."""
        normalized_path = os.path.normpath(path).replace("\\", "/")

        if normalized_path in self._artifacts:
            raise ArtifactConflictError(
                f"Duplicate artifact path detected: '{normalized_path}' already registered by "
                f"'{self._artifacts[normalized_path].source_factory}'."
            )

        # Secret audit
        for pattern in SECRET_PATTERNS:
            if pattern.search(content):
                raise SecurityViolationError(
                    f"Secret leak detected in artifact '{normalized_path}' from '{source_factory}'."
                )

        artifact = RegisteredArtifact(
            path=normalized_path,
            content=content,
            file_type=file_type,
            platform=platform,
            source_factory=source_factory,
        )
        self._artifacts[normalized_path] = artifact
        return artifact

    def register_files(self, files: List[Any], source_factory: str) -> None:
        """Helper to register a list of GeneratedFile objects from a factory."""
        for f in files:
            path = getattr(f, "path", "")
            content = getattr(f, "content", "")
            file_type = str(getattr(f, "file_type", "UNKNOWN"))
            platform = str(getattr(f, "platform", "UNKNOWN"))
            self.register_artifact(path, content, file_type, platform, source_factory)

    def get_artifacts(self) -> List[RegisteredArtifact]:
        """Returns sorted list of registered artifacts."""
        return [self._artifacts[k] for k in sorted(self._artifacts.keys())]

    def to_manifest(self) -> Dict[str, Any]:
        """Generates a deterministic sorted manifest dictionary."""
        sorted_keys = sorted(self._artifacts.keys())
        total_lines = sum(self._artifacts[k].line_count for k in sorted_keys)
        return {
            "artifact_count": len(sorted_keys),
            "artifacts": [self._artifacts[k].to_dict() for k in sorted_keys],
            "total_line_count": total_lines,
        }

    def to_manifest_json(self) -> str:
        """Generates byte-identical JSON manifest string."""
        return json.dumps(self.to_manifest(), indent=2, sort_keys=True)

    def commit(self, output_directory: Optional[str] = None) -> List[str]:
        """Writes all registered artifacts atomically to disk if directory specified."""
        dest_dir = output_directory or self.target_dir
        if not dest_dir:
            return []

        written = []
        try:
            for rel_path, art in sorted(self._artifacts.items()):
                full_path = os.path.join(dest_dir, rel_path)
                os.makedirs(os.path.dirname(full_path), exist_ok=True)
                with open(full_path, "w", encoding="utf-8") as f:
                    f.write(art.content)
                written.append(full_path)
            self._written_files.extend(written)
            return written
        except Exception as e:
            self.rollback()
            raise IOError(f"Failed to commit artifacts to disk: {e}") from e

    def rollback(self) -> None:
        """Rolls back all files written to disk during generation."""
        for fpath in reversed(self._written_files):
            try:
                if os.path.exists(fpath):
                    os.remove(fpath)
            except Exception:
                pass
        self._written_files.clear()
