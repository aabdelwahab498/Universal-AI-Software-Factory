"""
ProjectFingerprint Component (v1.0.0)
Generates deterministic SHA256 cryptographic fingerprints of mobile project structures and dependency signatures.
"""

from __future__ import annotations
import hashlib
from pathlib import Path
from typing import Dict, Any, List
from mobile_factory.analyzers.pubspec_reader import PubspecData


class ProjectFingerprint:
    """Fingerprint engine computing unique deterministic hashes for mobile codebases."""

    def compute_fingerprint(
        self,
        project_name: str,
        pubspec: PubspecData,
        file_paths: List[str]
    ) -> str:
        """Computes SHA256 hex digest summarizing project layout, name, version, and dependencies."""
        hasher = hashlib.sha256()

        hasher.update(project_name.encode("utf-8"))
        hasher.update(pubspec.version.encode("utf-8"))

        # Dependencies digest
        sorted_deps = sorted(list(pubspec.dependencies.keys()))
        for dep in sorted_deps:
            hasher.update(f"{dep}:{pubspec.dependencies[dep]}".encode("utf-8"))

        # File paths digest
        for fp in sorted(file_paths):
            hasher.update(fp.encode("utf-8"))

        return hasher.hexdigest()
