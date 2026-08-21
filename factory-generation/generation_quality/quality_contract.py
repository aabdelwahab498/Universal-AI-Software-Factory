"""
Canonical Quality Contract (v0.19.1)
Defines structured diagnostic models, severity levels, quality status codes,
and deterministic quality audit result contracts.
"""

from typing import Dict, Any, List, Optional
from enum import Enum
from dataclasses import dataclass, field


class DiagnosticSeverity(str, Enum):
    CRITICAL = "CRITICAL"
    ERROR = "ERROR"
    WARNING = "WARNING"
    INFO = "INFO"


class QualityStatus(str, Enum):
    PASS = "PASS"
    WARNING = "WARNING"
    FAIL = "FAIL"
    UNSUPPORTED_STACK = "UNSUPPORTED_STACK"
    NOT_EVALUATED = "NOT_EVALUATED"


@dataclass
class QualityDiagnostic:
    """
    Structured diagnostic item representing a quality issue or finding.
    """
    severity: DiagnosticSeverity
    rule_id: str
    message: str
    file: Optional[str] = None
    line: Optional[int] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "severity": self.severity.value if isinstance(self.severity, Enum) else str(self.severity),
            "rule_id": self.rule_id,
            "message": self.message,
            "file": self.file,
            "line": self.line,
            "metadata": self.metadata
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "QualityDiagnostic":
        sev_raw = data.get("severity", DiagnosticSeverity.INFO)
        sev = DiagnosticSeverity(sev_raw) if isinstance(sev_raw, str) and sev_raw in DiagnosticSeverity._value2member_map_ else sev_raw
        return cls(
            severity=sev,
            rule_id=data.get("rule_id", "UNKNOWN"),
            message=data.get("message", ""),
            file=data.get("file"),
            line=data.get("line"),
            metadata=data.get("metadata", {})
        )


@dataclass
class QualityAuditResult:
    """
    Canonical result model produced by Quality Pipeline and Stack Quality Adapters.
    Enforces immutable acceptance semantics: accepted cannot be True if CRITICAL/ERROR diagnostics exist
    or if status is FAIL/UNSUPPORTED_STACK.
    """
    status: QualityStatus = QualityStatus.PASS
    language: str = "python"
    framework: str = "fastapi"
    diagnostics: List[QualityDiagnostic] = field(default_factory=list)
    checks_summary: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)

    @property
    def accepted(self) -> bool:
        """
        Deterministic acceptance semantics.
        MUST NOT accept if status is FAIL or UNSUPPORTED_STACK,
        or if any diagnostic has CRITICAL or ERROR severity.
        """
        if self.status in (QualityStatus.FAIL, QualityStatus.UNSUPPORTED_STACK):
            return False

        blocking_severities = {DiagnosticSeverity.CRITICAL, DiagnosticSeverity.ERROR, "CRITICAL", "ERROR"}
        for diag in self.diagnostics:
            sev = diag.severity.value if isinstance(diag.severity, Enum) else str(diag.severity)
            if sev in blocking_severities:
                return False

        return True

    def to_dict(self) -> Dict[str, Any]:
        status_val = self.status.value if isinstance(self.status, Enum) else str(self.status)

        res = {
            "accepted": self.accepted,
            "status": status_val,
            "language": self.language,
            "framework": self.framework,
            "diagnostics": [d.to_dict() for d in self.diagnostics],
            "checks_summary": self.checks_summary,
            "metadata": self.metadata,
            "security_engine_pass": self.checks_summary.get("security_engine_pass", self.accepted),
            "knowledge_engine_pass": self.checks_summary.get("knowledge_engine_pass", True),
            "review_engine_pass": self.checks_summary.get("review_engine_pass", True),
            "evolution_engine_pass": self.checks_summary.get("evolution_engine_pass", True),
        }
        return res
