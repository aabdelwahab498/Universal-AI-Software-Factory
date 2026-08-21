"""
ProjectDiscoveryService Implementation (v1.0.0)
Orchestrates mobile project discovery components to emit complete MobileProjectProfile objects.
Implements IMobileProjectAnalyzer interface contract.
"""

from __future__ import annotations
from pathlib import Path
from typing import Optional
from mobile_factory.contracts.analyzer_contract import IMobileProjectAnalyzer
from mobile_factory.models.project_profile import MobileProjectProfile, FlutterProjectMetadata
from mobile_factory.core.context import ExecutionContext
from mobile_factory.core.exceptions import MobileProjectAnalysisError
from mobile_factory.analyzers.manifest_loader import ProjectManifestLoader
from mobile_factory.analyzers.dependency_scanner import DependencyScanner
from mobile_factory.analyzers.directory_graph import DirectoryGraphBuilder
from mobile_factory.analyzers.platform_detector import PlatformDetector
from mobile_factory.analyzers.technology_detector import TechnologyDetector
from mobile_factory.analyzers.hint_collector import ArchitectureHintCollector
from mobile_factory.analyzers.fingerprint import ProjectFingerprint
from mobile_factory.analyzers.project_scanner import ProjectScanner, ProjectStructureAnalyzer


class ProjectDiscoveryService(IMobileProjectAnalyzer):
    """
    Service: ProjectDiscoveryService

    Purpose:
        Orchestrates directory traversal, manifest loading, dependency scanning,
        platform identification, and architecture hint collection to produce
        strongly typed MobileProjectProfile objects.
    """

    def __init__(
        self,
        manifest_loader: Optional[ProjectManifestLoader] = None,
        dependency_scanner: Optional[DependencyScanner] = None,
        directory_graph_builder: Optional[DirectoryGraphBuilder] = None,
        platform_detector: Optional[PlatformDetector] = None,
        technology_detector: Optional[TechnologyDetector] = None,
        hint_collector: Optional[ArchitectureHintCollector] = None,
        fingerprint_engine: Optional[ProjectFingerprint] = None,
        project_scanner: Optional[ProjectScanner] = None
    ) -> None:
        self.manifest_loader = manifest_loader or ProjectManifestLoader()
        self.dependency_scanner = dependency_scanner or DependencyScanner()
        self.graph_builder = directory_graph_builder or DirectoryGraphBuilder()
        self.platform_detector = platform_detector or PlatformDetector()
        self.technology_detector = technology_detector or TechnologyDetector()
        self.hint_collector = hint_collector or ArchitectureHintCollector()
        self.fingerprint_engine = fingerprint_engine or ProjectFingerprint()
        self.project_scanner = project_scanner or ProjectScanner()
        self.structure_analyzer = ProjectStructureAnalyzer()

    def analyze_project(
        self,
        project_path: Path,
        context: ExecutionContext
    ) -> MobileProjectProfile:
        """
        Scans a mobile project directory and constructs a complete MobileProjectProfile.

        Args:
            project_path: Path to target project repository root.
            context: Active ExecutionContext tracking session diagnostics.

        Returns:
            MobileProjectProfile containing complete metadata and topological analysis.
        """
        context.add_diagnostic(f"Beginning project discovery scanning at '{project_path}'...")

        if not project_path.exists():
            raise MobileProjectAnalysisError(f"Target project path '{project_path}' does not exist.")

        # 1. Load manifests
        manifests = self.manifest_loader.load_manifests(project_path)
        pubspec = manifests.pubspec

        # 2. Scan dependencies
        dep_profile = self.dependency_scanner.scan_dependencies(pubspec)

        # 3. Detect target platforms
        platforms = self.platform_detector.detect_platforms(project_path)

        # 4. Detect technology & project type
        tech_profile = self.technology_detector.detect_technology(project_path, pubspec, platforms)

        # 5. Collect architecture layout hints
        lib_path = project_path / "lib"
        arch_hints = self.hint_collector.collect_hints(lib_path)

        # 6. Scan directory statistics
        scan_stats = self.project_scanner.scan_directory(project_path)
        structure_eval = self.structure_analyzer.analyze_structure(scan_stats)

        # 7. Build directory layout graph
        graph = self.graph_builder.build_graph(project_path)

        # 8. Compute cryptographic fingerprint
        fingerprint = self.fingerprint_engine.compute_fingerprint(
            pubspec.name,
            pubspec,
            scan_stats.file_list
        )

        # Build Metadata object
        metadata = FlutterProjectMetadata(
            flutter_version=pubspec.environment_flutter,
            dart_version=pubspec.environment_dart,
            supported_platforms=platforms.supported_platforms,
            dependencies=pubspec.dependencies,
            dev_dependencies=pubspec.dev_dependencies,
            assets=pubspec.assets
        )

        # Construct MobileProjectProfile
        profile = MobileProjectProfile(
            repo_path=str(project_path),
            project_name=pubspec.name,
            metadata=metadata,
            detected_architecture=arch_hints.suggested_architecture,
            detected_state_management=dep_profile.detected_state_management,
            file_count=scan_stats.total_files,
            directory_structure=graph,
            technical_debt_items=[]
        )

        context.record_stage("DISCOVERY_ANALYSIS", "COMPLETED")
        context.add_diagnostic(f"Discovery completed for '{pubspec.name}' (Type: {tech_profile.project_type}, Files: {scan_stats.total_files}).")

        return profile
