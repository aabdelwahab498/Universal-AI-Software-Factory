"""
Cross-Platform Application Generation Domain Models (v1.0.0)
Defines GenerationRequest, GenerationStrategy, ApplicationBlueprint, GeneratedArtifact, GeneratedProject, GenerationReport, and GenerationStatus dataclasses.
"""

from __future__ import annotations
import uuid
import hashlib
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional


@dataclass
class GenerationRequest:
    """Represents a request to generate a new cross-platform application."""
    spec_name: str
    target_platforms: List[str] = field(default_factory=list)  # FLUTTER, REACT, DOTNET_BACKEND, FASTAPI_AI
    architecture_style: str = "CLEAN_ARCHITECTURE"
    request_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Serializes request to dictionary."""
        return {
            "request_id": self.request_id,
            "spec_name": self.spec_name,
            "target_platforms": self.target_platforms,
            "architecture_style": self.architecture_style,
            "timestamp": self.timestamp
        }


@dataclass
class GenerationStrategy:
    """Represents the architectural & technology strategy derived from application requirements."""
    application_name: str
    target_platforms: List[str] = field(default_factory=list)
    frontend_architecture: str = "FLUTTER_CLEAN_BLOC"
    web_architecture: str = "REACT_TYPESCRIPT_VITE"
    backend_architecture: str = "ASPNET_CORE_CLEAN"
    ai_architecture: str = "FASTAPI_AGENT_SERVICE"
    database_type: str = "POSTGRESQL"
    integration_points: List[str] = field(default_factory=list)
    strategy_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        """Serializes strategy to dictionary."""
        return {
            "strategy_id": self.strategy_id,
            "application_name": self.application_name,
            "target_platforms": self.target_platforms,
            "frontend_architecture": self.frontend_architecture,
            "web_architecture": self.web_architecture,
            "backend_architecture": self.backend_architecture,
            "ai_architecture": self.ai_architecture,
            "database_type": self.database_type,
            "integration_points": self.integration_points
        }


@dataclass
class ApplicationBlueprint:
    """Represents the structural master blueprint for cross-platform generation."""
    application_name: str
    project_tree: Dict[str, Any] = field(default_factory=dict)
    modules: List[str] = field(default_factory=list)
    layers: List[str] = field(default_factory=list)
    dependencies: Dict[str, List[str]] = field(default_factory=dict)
    api_contracts: List[Dict[str, Any]] = field(default_factory=list)
    environment_config: Dict[str, Any] = field(default_factory=dict)
    blueprint_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        """Serializes blueprint to dictionary."""
        return {
            "blueprint_id": self.blueprint_id,
            "application_name": self.application_name,
            "project_tree": self.project_tree,
            "modules": self.modules,
            "layers": self.layers,
            "dependencies": self.dependencies,
            "api_contracts_count": len(self.api_contracts),
            "environment_config": self.environment_config
        }


@dataclass
class GeneratedArtifact:
    """Represents a generated code file or configuration artifact."""
    relative_path: str
    content: str
    language: str  # DART, TYPESCRIPT, CSHARP, PYTHON, YAML, JSON, MARKDOWN
    platform: str  # FLUTTER, REACT, DOTNET_BACKEND, FASTAPI_AI, COMMON
    checksum: str = field(default_factory=str)
    artifact_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def __post_init__(self) -> None:
        if not self.checksum and self.content:
            self.checksum = hashlib.sha256(self.content.encode("utf-8")).hexdigest()

    def to_dict(self) -> Dict[str, Any]:
        """Serializes artifact to dictionary."""
        return {
            "artifact_id": self.artifact_id,
            "relative_path": self.relative_path,
            "language": self.language,
            "platform": self.platform,
            "checksum": self.checksum,
            "loc": len(self.content.splitlines())
        }


@dataclass
class GeneratedProject:
    """Represents a fully generated platform project containing artifacts and dependencies."""
    project_name: str
    platform: str
    root_path: str
    artifacts: List[GeneratedArtifact] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    project_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        """Serializes generated project to dictionary."""
        return {
            "project_id": self.project_id,
            "project_name": self.project_name,
            "platform": self.platform,
            "root_path": self.root_path,
            "artifacts_count": len(self.artifacts),
            "artifacts": [a.to_dict() for a in self.artifacts],
            "dependencies": self.dependencies
        }


@dataclass
class GenerationReport:
    """Master report summarizing cross-platform application generation."""
    application_name: str
    status: str  # SUCCESS, BLOCKED, FAILED
    generated_projects: List[GeneratedProject] = field(default_factory=list)
    total_files: int = 0
    total_loc: int = 0
    validation_status: str = "PASSED"
    report_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Serializes generation report to dictionary."""
        return {
            "report_id": self.report_id,
            "application_name": self.application_name,
            "status": self.status,
            "generated_projects_count": len(self.generated_projects),
            "generated_projects": [p.to_dict() for p in self.generated_projects],
            "total_files": self.total_files,
            "total_loc": self.total_loc,
            "validation_status": self.validation_status,
            "timestamp": self.timestamp
        }


@dataclass
class GenerationStatus:
    """Represents intermediate generation progress status."""
    phase: str
    progress_percentage: float = 0.0
    message: str = ""
    status_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        """Serializes status to dictionary."""
        return {
            "status_id": self.status_id,
            "phase": self.phase,
            "progress_percentage": round(self.progress_percentage, 2),
            "message": self.message
        }
