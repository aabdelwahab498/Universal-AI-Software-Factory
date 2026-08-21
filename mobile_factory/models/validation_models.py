"""
Validation Payload Models (v1.0.0)
Defines static analysis, OWASP security, and architecture quality gate validation results.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, Any, List


@dataclass
class DiagnosticItem:
    """Represents a single static analysis, security, or compilation diagnostic item."""

    severity: str  # ERROR, WARNING, INFO
    rule_id: str
    message: str
    file_path: str = ""
    line_number: int = 0

    def to_dict(self) -> Dict[str, Any]:
        """Serializes diagnostic item to dictionary."""
        return {
            "severity": self.severity,
            "rule_id": self.rule_id,
            "message": self.message,
            "file_path": self.file_path,
            "line_number": self.line_number
        }


@dataclass
class ValidationResult:
    """Consolidated Quality Gate validation result for generated Flutter codebase."""

    passed: bool
    quality_gate_stage: str
    test_coverage_percentage: float = 0.0
    critical_security_issues: int = 0
    diagnostics: List[DiagnosticItem] = field(default_factory=list)
    summary: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes validation result to dictionary."""
        return {
            "passed": self.passed,
            "quality_gate_stage": self.quality_gate_stage,
            "test_coverage_percentage": self.test_coverage_percentage,
            "critical_security_issues": self.critical_security_issues,
            "diagnostics_count": len(self.diagnostics)
        }
