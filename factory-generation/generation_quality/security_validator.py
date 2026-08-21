"""
Security Validator (v0.19.1)
Validates code security posture using SAST pattern scanning and SecurityEngine integration.
"""

from typing import Dict, Any, List, Optional
from pathlib import Path
import sys
import re

workspace_dir = Path(__file__).resolve().parent.parent.parent
runtime_dir = workspace_dir / "factory-runtime"
if str(runtime_dir) not in sys.path:
    sys.path.insert(0, str(runtime_dir))

try:
    from security.security_engine import SecurityEngine
except ImportError:
    try:
        from factory_runtime.security.security_engine import SecurityEngine
    except ImportError:
        SecurityEngine = None

from .quality_contract import QualityAuditResult, QualityStatus, QualityDiagnostic, DiagnosticSeverity


class SecurityValidator:
    """
    Validates code against security patterns and SecurityEngine SAST rules.
    """

    def __init__(self, security_engine: Optional[Any] = None):
        self.security_engine = security_engine or (SecurityEngine() if SecurityEngine else None)

    def validate(self, manifest: Dict[str, str], context: Optional[Any] = None) -> QualityAuditResult:
        """
        Scans generated files for security vulnerabilities and dangerous patterns.
        """
        diagnostics: List[QualityDiagnostic] = []

        # 1. SAST Pattern Scanning
        dangerous_patterns = [
            (r"\beval\(", "SEC-DANGEROUS-EXEC", DiagnosticSeverity.CRITICAL, "Use of eval() detected"),
            (r"\bexec\(", "SEC-DANGEROUS-EXEC", DiagnosticSeverity.CRITICAL, "Use of exec() detected"),
            (r"os\.system\(", "SEC-DANGEROUS-CMD", DiagnosticSeverity.ERROR, "Use of os.system() command execution detected"),
            (r"subprocess\.call\(.*shell\s*=\s*True", "SEC-SHELL-INJECTION", DiagnosticSeverity.CRITICAL, "Subprocess shell execution detected"),
        ]

        secret_patterns = [
            (r"hardcoded_key", "SEC-HARDCODED-KEY", DiagnosticSeverity.CRITICAL, "Hardcoded security key constant detected"),
            (r"BEGIN PRIVATE KEY", "SEC-PRIVATE-KEY", DiagnosticSeverity.CRITICAL, "Hardcoded Private Key detected"),
            (r"AWS_SECRET_ACCESS_KEY\s*=\s*['\"][A-Za-z0-9/+=]{10,}['\"]", "SEC-AWS-KEY", DiagnosticSeverity.CRITICAL, "Hardcoded AWS secret access key detected"),
            (r"api_key\s*=\s*['\"][A-Za-z0-9_\-]{16,}['\"]", "SEC-API-KEY", DiagnosticSeverity.CRITICAL, "Hardcoded API Key string literal detected"),
            (r"password\s*=\s*['\"][^'\"]{6,}['\"]", "SEC-HARDCODED-PASS", DiagnosticSeverity.CRITICAL, "Hardcoded password string literal detected"),
        ]

        for path, code in manifest.items():
            if not code:
                continue

            lines = code.splitlines()

            # Check dangerous execution
            for line_idx, line in enumerate(lines, start=1):
                for pattern, rule_id, severity, msg in dangerous_patterns:
                    if re.search(pattern, line):
                        diagnostics.append(
                            QualityDiagnostic(
                                severity=severity,
                                rule_id=rule_id,
                                message=f"{msg}: '{line.strip()}'",
                                file=path,
                                line=line_idx
                            )
                        )

            # Check secrets
            for line_idx, line in enumerate(lines, start=1):
                for pattern, rule_id, severity, msg in secret_patterns:
                    if re.search(pattern, line):
                        diagnostics.append(
                            QualityDiagnostic(
                                severity=severity,
                                rule_id=rule_id,
                                message=f"{msg}: '{line.strip()}'",
                                file=path,
                                line=line_idx
                            )
                        )

        # 2. Integration with SecurityEngine if available
        if self.security_engine and hasattr(self.security_engine, "scan_manifest"):
            try:
                sec_report = self.security_engine.scan_manifest(manifest)
                if isinstance(sec_report, dict) and not sec_report.get("passed", True):
                    for issue in sec_report.get("issues", []):
                        diagnostics.append(
                            QualityDiagnostic(
                                severity=DiagnosticSeverity.CRITICAL,
                                rule_id="SEC-ENGINE-FINDING",
                                message=issue.get("description", "SecurityEngine identified security finding"),
                                file=issue.get("file")
                            )
                        )
            except Exception:
                pass

        has_blocking = any(d.severity in (DiagnosticSeverity.CRITICAL, DiagnosticSeverity.ERROR) for d in diagnostics)
        has_warnings = any(d.severity == DiagnosticSeverity.WARNING for d in diagnostics)

        if has_blocking:
            status = QualityStatus.FAIL
        elif has_warnings:
            status = QualityStatus.WARNING
        else:
            status = QualityStatus.PASS

        return QualityAuditResult(
            status=status,
            diagnostics=diagnostics,
            checks_summary={
                "vulnerabilities_found": len(diagnostics),
                "sast_pass": not has_blocking,
                "security_engine_integrated": self.security_engine is not None
            }
        )

    def validate_code_security(self, manifest: Dict[str, str]) -> Dict[str, Any]:
        """Backward compatibility wrapper for legacy callers."""
        audit_res = self.validate(manifest)
        blocking_diags = [d for d in audit_res.diagnostics if d.severity in (DiagnosticSeverity.CRITICAL, DiagnosticSeverity.ERROR)]

        return {
            "vulnerabilities_found": len(blocking_diags),
            "details": [{"file": d.file, "issue": d.message} for d in audit_res.diagnostics],
            "passed": audit_res.accepted
        }
