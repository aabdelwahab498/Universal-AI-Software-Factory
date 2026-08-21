"""
ProjectManifestLoader Component (v1.0.0)
Loads and parses auxiliary project manifest files (pubspec.yaml, analysis_options.yaml, melos.yaml, build.yaml).
"""

from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Any, Optional
from mobile_factory.analyzers.pubspec_reader import PubspecReader, PubspecData


@dataclass
class ManifestSuite:
    """Container holding all discovered project configuration manifests."""

    pubspec: PubspecData = field(default_factory=PubspecData)
    has_pubspec: bool = False
    has_analysis_options: bool = False
    has_melos: bool = False
    has_build_yaml: bool = False
    manifest_paths: Dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes manifest suite summary to dictionary."""
        return {
            "pubspec": self.pubspec.to_dict(),
            "has_pubspec": self.has_pubspec,
            "has_analysis_options": self.has_analysis_options,
            "has_melos": self.has_melos,
            "has_build_yaml": self.has_build_yaml,
            "manifest_paths": self.manifest_paths
        }


class ProjectManifestLoader:
    """Loader engine for inspecting and reading all Dart/Flutter config manifests in a directory."""

    def __init__(self, reader: Optional[PubspecReader] = None) -> None:
        self.reader = reader or PubspecReader()

    def load_manifests(self, project_root: Path) -> ManifestSuite:
        """Inspects project root for configuration files and loads pubspec data."""
        suite = ManifestSuite()

        pubspec_file = project_root / "pubspec.yaml"
        if pubspec_file.exists():
            suite.pubspec = self.reader.read_pubspec(pubspec_file)
            suite.has_pubspec = True
            suite.manifest_paths["pubspec"] = str(pubspec_file)

        analysis_file = project_root / "analysis_options.yaml"
        if analysis_file.exists():
            suite.has_analysis_options = True
            suite.manifest_paths["analysis_options"] = str(analysis_file)

        melos_file = project_root / "melos.yaml"
        if melos_file.exists():
            suite.has_melos = True
            suite.manifest_paths["melos"] = str(melos_file)

        build_file = project_root / "build.yaml"
        if build_file.exists():
            suite.has_build_yaml = True
            suite.manifest_paths["build_yaml"] = str(build_file)

        return suite
