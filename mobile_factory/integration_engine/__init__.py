"""
Mobile Factory Autonomous Project Integration & API Composition Engine Package (v1.0.0)
Exposes ProjectIntegrationModel, IntegrationReport, APIContractGenerator, ServiceMapper,
FrontendConnectorGenerator, BackendConnectorGenerator, AIServiceConnectorGenerator,
EnvironmentBuilder, DockerComposer, IntegrationValidator, IntegrationPipelineAdapter,
IntegrationReportBuilder, and integration domain models.
"""

from __future__ import annotations

from mobile_factory.integration_engine.models import (
    ServiceEndpoint,
    APIContract,
    IntegrationConnection,
    EnvironmentVariable,
    DockerServiceDefinition,
    ProjectIntegrationModel,
    IntegrationReport,
)
from mobile_factory.integration_engine.api_contract import APIContractGenerator
from mobile_factory.integration_engine.service_mapper import ServiceMapper, ServiceDependencyGraph
from mobile_factory.integration_engine.integration_analyzer import IntegrationAnalyzer
from mobile_factory.integration_engine.frontend_connector import FrontendConnectorGenerator
from mobile_factory.integration_engine.backend_connector import BackendConnectorGenerator
from mobile_factory.integration_engine.ai_connector import AIServiceConnectorGenerator
from mobile_factory.integration_engine.environment_builder import EnvironmentBuilder
from mobile_factory.integration_engine.docker_composer import DockerComposer
from mobile_factory.integration_engine.integration_validator import IntegrationValidator
from mobile_factory.integration_engine.report_builder import IntegrationReportBuilder
from mobile_factory.integration_engine.pipeline_adapter import IntegrationPipelineAdapter

__all__ = [
    "ServiceEndpoint",
    "APIContract",
    "IntegrationConnection",
    "EnvironmentVariable",
    "DockerServiceDefinition",
    "ProjectIntegrationModel",
    "IntegrationReport",
    "APIContractGenerator",
    "ServiceMapper",
    "ServiceDependencyGraph",
    "IntegrationAnalyzer",
    "FrontendConnectorGenerator",
    "BackendConnectorGenerator",
    "AIServiceConnectorGenerator",
    "EnvironmentBuilder",
    "DockerComposer",
    "IntegrationValidator",
    "IntegrationReportBuilder",
    "IntegrationPipelineAdapter",
]
