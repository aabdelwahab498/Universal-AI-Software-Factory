"""
Mobile Factory Cross-Platform Application Generation Engine Package (v1.0.0)
Exposes ApplicationSpecification, ApplicationSpecValidator, GenerationStrategyEngine,
ApplicationBlueprintBuilder, MasterProjectGenerator, GenerationDependencyManager,
TemplateEngine, GenerationValidationAdapter, GenerationPipelineAdapter, GenerationReportBuilder,
and generation domain models.
"""

from __future__ import annotations

from mobile_factory.generation_engine.models import (
    GenerationRequest,
    GenerationStrategy,
    ApplicationBlueprint,
    GeneratedArtifact,
    GeneratedProject,
    GenerationReport,
    GenerationStatus,
)
from mobile_factory.generation_engine.application_spec import ApplicationSpecification, ApplicationSpecValidator
from mobile_factory.generation_engine.generation_strategy import GenerationStrategyEngine
from mobile_factory.generation_engine.blueprint_builder import ApplicationBlueprintBuilder
from mobile_factory.generation_engine.dependency_manager import GenerationDependencyManager
from mobile_factory.generation_engine.template_engine import TemplateEngine
from mobile_factory.generation_engine.platform_generators import (
    FlutterApplicationGenerator,
    ReactApplicationGenerator,
    DotNetBackendGenerator,
    FastAPIAIServiceGenerator,
)
from mobile_factory.generation_engine.project_generator import MasterProjectGenerator
from mobile_factory.generation_engine.validation_adapter import GenerationValidationAdapter
from mobile_factory.generation_engine.report_builder import GenerationReportBuilder
from mobile_factory.generation_engine.pipeline_adapter import GenerationPipelineAdapter

__all__ = [
    "GenerationRequest",
    "GenerationStrategy",
    "ApplicationBlueprint",
    "GeneratedArtifact",
    "GeneratedProject",
    "GenerationReport",
    "GenerationStatus",
    "ApplicationSpecification",
    "ApplicationSpecValidator",
    "GenerationStrategyEngine",
    "ApplicationBlueprintBuilder",
    "GenerationDependencyManager",
    "TemplateEngine",
    "FlutterApplicationGenerator",
    "ReactApplicationGenerator",
    "DotNetBackendGenerator",
    "FastAPIAIServiceGenerator",
    "MasterProjectGenerator",
    "GenerationValidationAdapter",
    "GenerationReportBuilder",
    "GenerationPipelineAdapter",
]
