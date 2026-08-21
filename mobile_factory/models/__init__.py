"""
Mobile Factory Domain Models Module.
Exposes dataclass domain structures for mobile projects, architecture, API contracts, code generation, validation, deployment, and semantic models.
"""

from __future__ import annotations

from mobile_factory.models.project_profile import FlutterProjectMetadata, MobileProjectProfile
from mobile_factory.models.architecture_profile import ArchitectureProfile, StateManagementProfile
from mobile_factory.models.api_profile import EndpointSpec, ApiContractProfile
from mobile_factory.models.generation_models import GenerationRequest, GenerationResult
from mobile_factory.models.validation_models import DiagnosticItem, ValidationResult
from mobile_factory.models.deployment_profile import BuildArtifact, DeploymentProfile
from mobile_factory.models.semantic_models import (
    TypeSemanticInfo, FieldSemanticInfo, MethodSemanticInfo, ClassSemanticInfo,
    InheritanceRelation, DependencyRelation, UsageRelation, ArchitectureNode,
    ArchitectureEdge, SemanticGraph, SemanticProjectModel
)

__all__ = [
    "FlutterProjectMetadata",
    "MobileProjectProfile",
    "ArchitectureProfile",
    "StateManagementProfile",
    "EndpointSpec",
    "ApiContractProfile",
    "GenerationRequest",
    "GenerationResult",
    "DiagnosticItem",
    "ValidationResult",
    "BuildArtifact",
    "DeploymentProfile",
    "TypeSemanticInfo",
    "FieldSemanticInfo",
    "MethodSemanticInfo",
    "ClassSemanticInfo",
    "InheritanceRelation",
    "DependencyRelation",
    "UsageRelation",
    "ArchitectureNode",
    "ArchitectureEdge",
    "SemanticGraph",
    "SemanticProjectModel",
]
