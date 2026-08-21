"""
Flutter Project Profiler (v1.0.0)
Scans Flutter workspace structures (pubspec.yaml, lib/, android/, ios/, assets/, test/) and computes project complexity metrics.
"""

from __future__ import annotations
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Any, List, Optional
from mobile_factory.analyzers.pubspec_reader import PubspecReader


@dataclass
class FlutterProjectProfile:
    """Represents a comprehensive architectural & structural profile of a Flutter repository."""
    project_name: str
    flutter_version: str = "3.x"
    dart_version: str = "3.x"
    dart_files_count: int = 0
    dependencies: List[str] = field(default_factory=list)
    dev_dependencies: List[str] = field(default_factory=list)
    folders: List[str] = field(default_factory=list)
    features: List[str] = field(default_factory=list)
    complexity_score: float = 0.0
    total_lines_of_code: int = 0

    def to_dict(self) -> Dict[str, Any]:
        """Serializes project profile to dictionary."""
        return {
            "project_name": self.project_name,
            "flutter_version": self.flutter_version,
            "dart_version": self.dart_version,
            "dart_files_count": self.dart_files_count,
            "dependencies_count": len(self.dependencies),
            "dependencies": self.dependencies,
            "dev_dependencies": self.dev_dependencies,
            "folders": self.folders,
            "features": self.features,
            "complexity_score": round(self.complexity_score, 2),
            "total_lines_of_code": self.total_lines_of_code
        }


class FlutterProjectProfiler:
    """Profiler engine scanning directory structures and extracting metadata and complexity metrics."""

    def __init__(self, pubspec_reader: Optional[PubspecReader] = None) -> None:
        self.pubspec_reader = pubspec_reader or PubspecReader()

    def profile_project(self, workspace_root: Path) -> FlutterProjectProfile:
        """
        Profiles a Flutter repository at workspace_root.

        Returns:
            FlutterProjectProfile detailing files count, folders, dependencies, features, and complexity.
        """
        project_name = workspace_root.name
        flutter_ver = "3.x"
        dart_ver = "3.x"
        deps: List[str] = []
        dev_deps: List[str] = []

        pubspec_path = workspace_root / "pubspec.yaml"
        if pubspec_path.exists():
            pub_data = self.pubspec_reader.read_pubspec(pubspec_path)
            project_name = pub_data.name or project_name
            flutter_ver = pub_data.environment_flutter or flutter_ver
            dart_ver = pub_data.environment_dart or dart_ver
            deps = list(pub_data.dependencies.keys())
            dev_deps = list(pub_data.dev_dependencies.keys())

        dart_files_count = 0
        total_loc = 0
        folders_set = set()
        features_set = set()

        lib_dir = workspace_root / "lib"
        if lib_dir.exists():
            for p in lib_dir.rglob("*.dart"):
                dart_files_count += 1
                try:
                    rel_dir = p.relative_to(lib_dir).parent
                    if str(rel_dir) != ".":
                        folders_set.add(str(rel_dir))
                        parts = rel_dir.parts
                        if parts and parts[0] == "features" and len(parts) > 1:
                            features_set.add(parts[1])
                        elif parts and parts[0] not in ["domain", "data", "presentation", "core", "app"]:
                            features_set.add(parts[0])

                    loc = len(p.read_text(encoding="utf-8", errors="ignore").splitlines())
                    total_loc += loc
                except Exception:
                    pass

        # Compute logarithmic complexity score (0 - 100)
        loc_score = min(50.0, (total_loc / 200.0))
        deps_score = min(30.0, len(deps) * 1.5)
        files_score = min(20.0, dart_files_count * 0.5)
        complexity_score = min(100.0, loc_score + deps_score + files_score)

        return FlutterProjectProfile(
            project_name=project_name,
            flutter_version=flutter_ver,
            dart_version=dart_ver,
            dart_files_count=dart_files_count,
            dependencies=deps,
            dev_dependencies=dev_deps,
            folders=sorted(list(folders_set)),
            features=sorted(list(features_set)),
            complexity_score=complexity_score,
            total_lines_of_code=total_loc
        )
