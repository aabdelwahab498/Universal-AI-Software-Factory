"""
Autonomous Code Generation Intelligence Engine Package (v1.0.0)
Sprint 6.3 - Universal AI Software Factory
"""

from mobile_factory.code_generation.models import (
    DomainEntityField,
    DomainEntity,
    GeneratedFile,
    GeneratedProject,
    CompilationResult,
    ArchitectureQualityScore,
    CodeGenerationSpec,
    CodeGenerationReport,
)
from mobile_factory.code_generation.domain_generator import DomainCodeGenerator
from mobile_factory.code_generation.backend_generator import BackendCodeGenerator
from mobile_factory.code_generation.frontend_generator import FrontendCodeGenerator
from mobile_factory.code_generation.flutter_generator import FlutterCodeGenerator
from mobile_factory.code_generation.react_generator import ReactCodeGenerator
from mobile_factory.code_generation.database_generator import DatabaseCodeGenerator
from mobile_factory.code_generation.fastapi_generator import FastAPICodeGenerator
from mobile_factory.code_generation.infrastructure_generator import InfrastructureCodeGenerator
from mobile_factory.code_generation.dependency_injection_generator import DependencyInjectionGenerator
from mobile_factory.code_generation.validation_generator import ValidationCodeGenerator
from mobile_factory.code_generation.api_client_generator import APIClientGenerator
from mobile_factory.code_generation.routing_generator import RoutingCodeGenerator
from mobile_factory.code_generation.localization_generator import LocalizationCodeGenerator
from mobile_factory.code_generation.documentation_generator import DocumentationCodeGenerator
from mobile_factory.code_generation.project_assembler import ProjectAssembler
from mobile_factory.code_generation.pipeline_adapter import CodeGenerationPipelineAdapter
from mobile_factory.code_generation.report_builder import CodeGenerationReportBuilder

__all__ = [
    "DomainEntityField",
    "DomainEntity",
    "GeneratedFile",
    "GeneratedProject",
    "CompilationResult",
    "ArchitectureQualityScore",
    "CodeGenerationSpec",
    "CodeGenerationReport",
    "DomainCodeGenerator",
    "BackendCodeGenerator",
    "FrontendCodeGenerator",
    "FlutterCodeGenerator",
    "ReactCodeGenerator",
    "DatabaseCodeGenerator",
    "FastAPICodeGenerator",
    "InfrastructureCodeGenerator",
    "DependencyInjectionGenerator",
    "ValidationCodeGenerator",
    "APIClientGenerator",
    "RoutingCodeGenerator",
    "LocalizationCodeGenerator",
    "DocumentationCodeGenerator",
    "ProjectAssembler",
    "CodeGenerationPipelineAdapter",
    "CodeGenerationReportBuilder",
]
