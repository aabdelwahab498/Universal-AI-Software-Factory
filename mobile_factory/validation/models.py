"""
Validation Domain Models (v1.0.0)
Defines strongly typed models for compilation results, architecture regression results, semantic diff reports, test requirements, and release readiness reports.
"""

from __future__ import annotations
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional


@dataclass
class ValidationError:
    """Represents a compilation or syntax validation error."""
    message: str
    file_path: str = ""
    line: int = 1
    column: int = 1
    error_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        """Serializes validation error to dictionary."""
        return {
            "error_id": self.error_id,
            "message": self.message,
            "file_path": self.file_path,
            "line": self.line,
            "column": self.column
        }


@dataclass
class ValidationWarning:
    """Represents a non-blocking validation warning."""
    message: str
    file_path: str = ""
    severity: str = "WARNING"
    warning_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        """Serializes validation warning to dictionary."""
        return {
            "warning_id": self.warning_id,
            "message": self.message,
            "file_path": self.file_path,
            "severity": self.severity
        }


@dataclass
class CompilationValidationResult:
    """Represents the compilation and syntax validation outcome across generated Dart source files."""
    status: str  # PASS, FAIL
    errors: List[ValidationError] = field(default_factory=list)
    warnings: List[ValidationWarning] = field(default_factory=list)
    checked_files_count: int = 0

    def to_dict(self) -> Dict[str, Any]:
        """Serializes compilation result to dictionary."""
        return {
            "status": self.status,
            "checked_files_count": self.checked_files_count,
            "errors_count": len(self.errors),
            "warnings_count": len(self.warnings),
            "errors": [e.to_dict() for e in self.errors],
            "warnings": [w.to_dict() for w in self.warnings]
        }


@dataclass
class ArchitectureValidationResult:
    """Represents the architecture layer regression validation outcome."""
    status: str  # PASS, FAIL
    violations: List[Dict[str, Any]] = field(default_factory=list)
    clean_architecture_score: float = 1.0

    def to_dict(self) -> Dict[str, Any]:
        """Serializes architecture result to dictionary."""
        return {
            "status": self.status,
            "clean_architecture_score": round(self.clean_architecture_score, 4),
            "violations_count": len(self.violations),
            "violations": self.violations
        }


@dataclass
class SemanticChangeReport:
    """Represents a semantic diff comparing project models before and after transformation."""
    added_classes: List[str] = field(default_factory=list)
    removed_classes: List[str] = field(default_factory=list)
    changed_dependencies: List[Dict[str, Any]] = field(default_factory=list)
    changed_inheritance: List[Dict[str, Any]] = field(default_factory=list)
    changed_public_apis: List[Dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes semantic change report to dictionary."""
        return {
            "added_classes_count": len(self.added_classes),
            "added_classes": self.added_classes,
            "removed_classes_count": len(self.removed_classes),
            "removed_classes": self.removed_classes,
            "changed_dependencies_count": len(self.changed_dependencies),
            "changed_inheritance_count": len(self.changed_inheritance),
            "changed_public_apis_count": len(self.changed_public_apis)
        }


@dataclass
class TestValidationResult:
    """Represents test discovery and required verification steps."""
    detected_unit_tests: int = 0
    detected_widget_tests: int = 0
    required_checks: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes test validation result to dictionary."""
        return {
            "detected_unit_tests": self.detected_unit_tests,
            "detected_widget_tests": self.detected_widget_tests,
            "required_checks": self.required_checks
        }


@dataclass
class ReleaseReadinessReport:
    """Represents the final release readiness evaluation."""
    release_status: str  # READY, WARNING, BLOCKED
    confidence: float = 1.0
    checks_passed: int = 0
    total_checks: int = 0
    warnings: List[str] = field(default_factory=list)
    blocking_errors: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes release readiness report to dictionary."""
        return {
            "release_status": self.release_status,
            "confidence": round(self.confidence, 4),
            "checks_passed": self.checks_passed,
            "total_checks": self.total_checks,
            "warnings_count": len(self.warnings),
            "warnings": self.warnings,
            "blocking_errors_count": len(self.blocking_errors),
            "blocking_errors": self.blocking_errors
        }


@dataclass
class ValidationGateResult:
    """Master output returned by ValidationGate consolidating all validation layers."""
    gate_passed: bool
    readiness_report: ReleaseReadinessReport
    compilation_result: CompilationValidationResult
    architecture_result: ArchitectureValidationResult
    semantic_change_report: SemanticChangeReport
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Serializes validation gate result to dictionary."""
        return {
            "gate_passed": self.gate_passed,
            "timestamp": self.timestamp,
            "readiness_report": self.readiness_report.to_dict(),
            "compilation_result": self.compilation_result.to_dict(),
            "architecture_result": self.architecture_result.to_dict(),
            "semantic_change_report": self.semantic_change_report.to_dict()
        }
