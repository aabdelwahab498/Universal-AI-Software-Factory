"""
Mobile Factory Analyzers Package (v1.0.0)
Exposes project discovery, topological scanning, manifest loading, platform detection, and Dart semantic analysis services.
"""

from __future__ import annotations

from mobile_factory.analyzers.pubspec_reader import PubspecReader, PubspecData
from mobile_factory.analyzers.manifest_loader import ProjectManifestLoader, ManifestSuite
from mobile_factory.analyzers.dependency_scanner import DependencyScanner, DependencyProfile
from mobile_factory.analyzers.file_classifier import FileClassifier, FileCategory
from mobile_factory.analyzers.directory_graph import DirectoryGraphBuilder
from mobile_factory.analyzers.platform_detector import PlatformDetector, PlatformSummary
from mobile_factory.analyzers.technology_detector import TechnologyDetector, TechnologyProfile
from mobile_factory.analyzers.hint_collector import ArchitectureHintCollector, ArchitectureHints
from mobile_factory.analyzers.fingerprint import ProjectFingerprint
from mobile_factory.analyzers.project_scanner import ProjectScanner, ProjectStructureAnalyzer, ScanStatistics
from mobile_factory.analyzers.discovery_service import ProjectDiscoveryService
from mobile_factory.analyzers.symbol_resolver import SymbolResolver, TypeResolver
from mobile_factory.analyzers.inheritance_analyzer import InheritanceAnalyzer
from mobile_factory.analyzers.dependency_analyzer import DependencyAnalyzer, ImportGraphAnalyzer
from mobile_factory.analyzers.relationship_analyzer import ClassRelationshipAnalyzer, MethodRelationshipAnalyzer
from mobile_factory.analyzers.architecture_graph_builder import ArchitectureGraphBuilder
from mobile_factory.analyzers.semantic_model_builder import SemanticModelBuilder
from mobile_factory.analyzers.semantic_analyzer import DartSemanticAnalyzer

__all__ = [
    "PubspecReader",
    "PubspecData",
    "ProjectManifestLoader",
    "ManifestSuite",
    "DependencyScanner",
    "DependencyProfile",
    "FileClassifier",
    "FileCategory",
    "DirectoryGraphBuilder",
    "PlatformDetector",
    "PlatformSummary",
    "TechnologyDetector",
    "TechnologyProfile",
    "ArchitectureHintCollector",
    "ArchitectureHints",
    "ProjectFingerprint",
    "ProjectScanner",
    "ProjectStructureAnalyzer",
    "ScanStatistics",
    "ProjectDiscoveryService",
    "SymbolResolver",
    "TypeResolver",
    "InheritanceAnalyzer",
    "DependencyAnalyzer",
    "ImportGraphAnalyzer",
    "ClassRelationshipAnalyzer",
    "MethodRelationshipAnalyzer",
    "ArchitectureGraphBuilder",
    "SemanticModelBuilder",
    "DartSemanticAnalyzer",
]
