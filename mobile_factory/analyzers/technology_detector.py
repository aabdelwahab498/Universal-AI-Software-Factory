"""
TechnologyDetector Component (v1.0.0)
Identifies project type (Flutter Application, Flutter Plugin, Flutter Package, Pure Dart Package, Melos Monorepo).
"""

from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Any
from mobile_factory.analyzers.pubspec_reader import PubspecData
from mobile_factory.analyzers.platform_detector import PlatformSummary


@dataclass
class TechnologyProfile:
    """Classification profile of the target codebase type."""

    project_type: str  # FLUTTER_APP, FLUTTER_PLUGIN, FLUTTER_PACKAGE, PURE_DART_PACKAGE, MELOS_MONOREPO, UNKNOWN
    is_flutter: bool = False
    is_monorepo: bool = False
    is_plugin: bool = False

    def to_dict(self) -> Dict[str, Any]:
        """Serializes technology profile to dictionary."""
        return {
            "project_type": self.project_type,
            "is_flutter": self.is_flutter,
            "is_monorepo": self.is_monorepo,
            "is_plugin": self.is_plugin
        }


class TechnologyDetector:
    """Detector engine classifying project technology stack."""

    def detect_technology(
        self,
        root_path: Path,
        pubspec: PubspecData,
        platform_summary: PlatformSummary
    ) -> TechnologyProfile:
        """Classifies codebase into a TechnologyProfile."""
        profile = TechnologyProfile(project_type="UNKNOWN")

        # Check monorepo
        if (root_path / "melos.yaml").exists():
            profile.is_monorepo = True

        # Check Flutter vs Dart
        if pubspec.is_flutter or "flutter" in pubspec.dependencies:
            profile.is_flutter = True
            if platform_summary.has_android or platform_summary.has_ios:
                profile.project_type = "FLUTTER_APP"
            else:
                profile.project_type = "FLUTTER_PACKAGE"
        elif pubspec.name != "unnamed_project":
            profile.project_type = "PURE_DART_PACKAGE"

        if profile.is_monorepo:
            profile.project_type = "MELOS_MONOREPO"

        return profile
