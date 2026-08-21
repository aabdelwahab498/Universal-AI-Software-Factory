"""
Autonomous AI Software Architect Engine Package (v1.0.0)
Sprint 7.1 - Universal AI Software Factory (FDL Stage 10)
"""

from mobile_factory.architecture_engine.models import (
    RequirementSpec,
    RequirementAnalysisReport,
    DomainArchitectureModel,
    ArchitectureDecision,
    TechStackDecision,
    DatabaseArchitectureReport,
    APIArchitectureReport,
    EventArchitectureReport,
    SecurityReport,
    ObservabilityReport,
    DeploymentReport,
    ADRRecord,
    RoadmapReport,
    ArchitectureValidationResult,
    MasterArchitectureReport,
)
from mobile_factory.architecture_engine.requirements_analyzer import RequirementsAnalyzer
from mobile_factory.architecture_engine.domain_discovery import DomainDiscoveryEngine
from mobile_factory.architecture_engine.architecture_selector import ArchitectureSelector
from mobile_factory.architecture_engine.technology_selector import TechnologySelector
from mobile_factory.architecture_engine.database_designer import DatabaseDesigner
from mobile_factory.architecture_engine.api_designer import APIDesigner
from mobile_factory.architecture_engine.security_architect import SecurityArchitect
from mobile_factory.architecture_engine.event_architect import EventArchitect
from mobile_factory.architecture_engine.observability_architect import ObservabilityArchitect
from mobile_factory.architecture_engine.deployment_architect import DeploymentArchitect
from mobile_factory.architecture_engine.integration_architect import IntegrationArchitect
from mobile_factory.architecture_engine.scalability_architect import ScalabilityArchitect
from mobile_factory.architecture_engine.adr_generator import ADRGenerator
from mobile_factory.architecture_engine.roadmap_builder import RoadmapBuilder
from mobile_factory.architecture_engine.quality_validator import QualityValidator
from mobile_factory.architecture_engine.report_builder import MasterReportBuilder
from mobile_factory.architecture_engine.decision_engine import ArchitectureDecisionEngine
from mobile_factory.architecture_engine.pipeline_adapter import ArchitecturePipelineAdapter

__all__ = [
    "RequirementSpec",
    "RequirementAnalysisReport",
    "DomainArchitectureModel",
    "ArchitectureDecision",
    "TechStackDecision",
    "DatabaseArchitectureReport",
    "APIArchitectureReport",
    "EventArchitectureReport",
    "SecurityReport",
    "ObservabilityReport",
    "DeploymentReport",
    "ADRRecord",
    "RoadmapReport",
    "ArchitectureValidationResult",
    "MasterArchitectureReport",
    "RequirementsAnalyzer",
    "DomainDiscoveryEngine",
    "ArchitectureSelector",
    "TechnologySelector",
    "DatabaseDesigner",
    "APIDesigner",
    "SecurityArchitect",
    "EventArchitect",
    "ObservabilityArchitect",
    "DeploymentArchitect",
    "IntegrationArchitect",
    "ScalabilityArchitect",
    "ADRGenerator",
    "RoadmapBuilder",
    "QualityValidator",
    "MasterReportBuilder",
    "ArchitectureDecisionEngine",
    "ArchitecturePipelineAdapter",
]
