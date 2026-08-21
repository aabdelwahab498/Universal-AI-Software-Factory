"""
Autonomous Code Generation Domain Models (v1.0.0)
Defines DomainEntityField, DomainEntity, GeneratedFile, GeneratedProject,
CompilationResult, ArchitectureQualityScore, CodeGenerationSpec, and CodeGenerationReport.
"""

from __future__ import annotations
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional


@dataclass
class DomainEntityField:
    """Represents an entity field definition in the domain model."""
    field_name: str
    field_type: str  # string, int, double, bool, datetime, uuid
    is_required: bool = True
    is_primary_key: bool = False
    description: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "field_name": self.field_name,
            "field_type": self.field_type,
            "is_required": self.is_required,
            "is_primary_key": self.is_primary_key,
            "description": self.description
        }


@dataclass
class DomainEntity:
    """Represents a domain entity with fields and relations."""
    entity_name: str
    fields: List[DomainEntityField] = field(default_factory=list)
    relationships: List[Dict[str, str]] = field(default_factory=list)
    description: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "entity_name": self.entity_name,
            "fields": [f.to_dict() for f in self.fields],
            "relationships": self.relationships,
            "description": self.description
        }


@dataclass
class GeneratedFile:
    """Represents a generated source code or asset file."""
    path: str
    content: str
    file_type: str  # DART, TS, CSHARP, PYTHON, SQL, DOCKER, YAML, MD, CONFIG
    platform: str   # FLUTTER, REACT, ASPNET, FASTAPI, DATABASE, INFRASTRUCTURE, DOCS
    line_count: int = 0

    def __post_init__(self):
        if not self.line_count:
            self.line_count = len(self.content.splitlines())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "path": self.path,
            "file_type": self.file_type,
            "platform": self.platform,
            "line_count": self.line_count
        }


@dataclass
class CompilationResult:
    """Represents the compilation and syntax validation result for a generated project."""
    is_successful: bool
    target_platform: str
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    syntax_check_passed: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return {
            "is_successful": self.is_successful,
            "target_platform": self.target_platform,
            "errors": self.errors,
            "warnings": self.warnings,
            "syntax_check_passed": self.syntax_check_passed
        }


@dataclass
class ArchitectureQualityScore:
    """Represents the Clean Architecture compliance score for generated code."""
    score: float  # 0.0 to 100.0
    clean_architecture_compliant: bool = True
    score_breakdown: Dict[str, float] = field(default_factory=dict)
    recommendations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "score": self.score,
            "clean_architecture_compliant": self.clean_architecture_compliant,
            "score_breakdown": self.score_breakdown,
            "recommendations": self.recommendations
        }


@dataclass
class GeneratedProject:
    """Represents a complete generated project for a platform."""
    project_name: str
    platform: str  # FLUTTER, REACT, ASPNET, FASTAPI, DATABASE, INFRASTRUCTURE
    root_dir: str
    files: List[GeneratedFile] = field(default_factory=list)
    total_lines: int = 0
    compilation_result: Optional[CompilationResult] = None
    architecture_score: Optional[ArchitectureQualityScore] = None

    def __post_init__(self):
        if not self.total_lines and self.files:
            self.total_lines = sum(f.line_count for f in self.files)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "project_name": self.project_name,
            "platform": self.platform,
            "root_dir": self.root_dir,
            "total_files": len(self.files),
            "total_lines": self.total_lines,
            "compilation": self.compilation_result.to_dict() if self.compilation_result else None,
            "architecture_score": self.architecture_score.to_dict() if self.architecture_score else None
        }


@dataclass
class CodeGenerationSpec:
    """Specification for full-stack autonomous code generation."""
    application_name: str
    target_platforms: List[str]  # FLUTTER, REACT, ASPNET, FASTAPI
    entities: List[DomainEntity] = field(default_factory=list)
    database_type: str = "PostgreSQL"
    auth_enabled: bool = True
    output_dir: str = "./generated"
    spec_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        return {
            "spec_id": self.spec_id,
            "application_name": self.application_name,
            "target_platforms": self.target_platforms,
            "entities": [e.to_dict() for e in self.entities],
            "database_type": self.database_type,
            "auth_enabled": self.auth_enabled,
            "output_dir": self.output_dir
        }


@dataclass
class CodeGenerationReport:
    """Master report compiled upon completion of autonomous code generation."""
    application_name: str
    status: str  # SUCCESS, WARNING, BLOCKED
    total_files: int
    total_lines_of_code: int
    compilation_readiness_score: float  # 0.0 to 100.0
    architecture_compliance_score: float  # 0.0 to 100.0
    generated_projects: List[GeneratedProject] = field(default_factory=list)
    validation_gate_status: str = "PASSED"
    generated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    report_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        return {
            "report_id": self.report_id,
            "application_name": self.application_name,
            "status": self.status,
            "total_files": self.total_files,
            "total_lines_of_code": self.total_lines_of_code,
            "compilation_readiness_score": self.compilation_readiness_score,
            "architecture_compliance_score": self.architecture_compliance_score,
            "validation_gate_status": self.validation_gate_status,
            "projects": [p.to_dict() for p in self.generated_projects],
            "generated_at": self.generated_at
        }
