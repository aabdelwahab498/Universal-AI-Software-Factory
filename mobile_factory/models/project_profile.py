"""
Mobile Project Profile Domain Models (v1.0.0)
Defines strongly typed metadata and topological profile data structures for Flutter mobile applications.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional


@dataclass
class FlutterProjectMetadata:
    """Represents SDK constraint parameters, package dependencies, and target platform configurations."""

    flutter_version: str = ">=3.19.0"
    dart_version: str = ">=3.3.0"
    supported_platforms: List[str] = field(default_factory=lambda: ["android", "ios"])
    dependencies: Dict[str, str] = field(default_factory=dict)
    dev_dependencies: Dict[str, str] = field(default_factory=dict)
    assets: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes metadata dataclass to dictionary."""
        return {
            "flutter_version": self.flutter_version,
            "dart_version": self.dart_version,
            "supported_platforms": self.supported_platforms,
            "dependencies_count": len(self.dependencies),
            "dev_dependencies_count": len(self.dev_dependencies),
            "assets_count": len(self.assets)
        }


@dataclass
class MobileProjectProfile:
    """Full topological map and metadata representation of a Flutter mobile application codebase."""

    repo_path: str
    project_name: str
    metadata: FlutterProjectMetadata = field(default_factory=FlutterProjectMetadata)
    detected_architecture: str = "UNKNOWN"
    detected_state_management: str = "UNKNOWN"
    file_count: int = 0
    directory_structure: Dict[str, Any] = field(default_factory=dict)
    technical_debt_items: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes project profile dataclass to dictionary."""
        return {
            "repo_path": self.repo_path,
            "project_name": self.project_name,
            "metadata": self.metadata.to_dict(),
            "detected_architecture": self.detected_architecture,
            "detected_state_management": self.detected_state_management,
            "file_count": self.file_count,
            "directory_structure": self.directory_structure,
            "technical_debt_count": len(self.technical_debt_items)
        }
