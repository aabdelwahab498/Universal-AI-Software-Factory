"""
IMobileProjectAnalyzer Abstract Contract (v1.0.0)
Defines the public interface for Flutter project topological scanning and dependency analysis.
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from pathlib import Path
from mobile_factory.models.project_profile import MobileProjectProfile
from mobile_factory.core.context import ExecutionContext


class IMobileProjectAnalyzer(ABC):
    """
    Interface: IMobileProjectAnalyzer

    Purpose:
        Scans a target Flutter project repository directory to extract metadata,
        topological file maps, SDK dependency bounds, and asset manifests.

    Responsibilities:
        - Analyze `pubspec.yaml` manifest dependencies and version constraints.
        - Map directory tree layout and identify `lib/`, `test/`, `android/`, `ios/` folders.
        - Extract global file statistics and flag technical debt indicators.

    Expected Inputs:
        - project_path: Absolute Path to root Flutter project repository directory.
        - context: Active ExecutionContext tracking session state and diagnostics.

    Expected Outputs:
        - MobileProjectProfile strongly typed data object representing complete project topology.

    Dependencies:
        - mobile_factory.models.project_profile.MobileProjectProfile
        - mobile_factory.core.context.ExecutionContext

    Extension Points:
        - Custom project analyzers for specialized monorepo or Melos multi-package configurations.
    """

    @abstractmethod
    def analyze_project(
        self,
        project_path: Path,
        context: ExecutionContext
    ) -> MobileProjectProfile:
        """
        Executes topological scanning against a Flutter project repository.

        Args:
            project_path: Path to target Flutter project directory.
            context: Session context tracking diagnostics and configurations.

        Returns:
            MobileProjectProfile containing complete metadata and topological analysis.
        """
        pass
