"""
Architecture Validator (v0.19.1)
Validates clean architecture boundary rules, prevents illegal cross-layer coupling,
and enforces stack-agnostic architectural layering standards.
"""

from typing import Dict, Any, List, Optional
import re
from .quality_contract import QualityAuditResult, QualityStatus, QualityDiagnostic, DiagnosticSeverity


class ArchitectureValidator:
    """
    Validates architectural coupling and layer boundary rules.
    """

    def validate(self, manifest: Dict[str, str], context: Optional[Any] = None) -> QualityAuditResult:
        """
        Performs stack-agnostic architectural inspections on manifest paths and import statements.
        """
        diagnostics: List[QualityDiagnostic] = []
        violations_count = 0

        # Known illegal coupling patterns: domain/core layer importing infrastructure/presentation/controllers
        domain_patterns = [r"^domain/", r"^core/", r"/domain/", r"/core/"]
        forbidden_in_domain = [
            (r"import\s+.*infrastructure", "Domain layer illegally imports infrastructure module"),
            (r"from\s+.*infrastructure\s+import", "Domain layer illegally imports infrastructure module"),
            (r"using\s+.*Infrastructure;", "Domain layer illegally depends on Infrastructure namespace"),
            (r"import\s+.*controller", "Domain layer illegally imports controller module"),
            (r"from\s+.*controller\s+import", "Domain layer illegally imports controller module"),
            (r"import\s+.*presentation", "Domain layer illegally imports presentation module"),
            (r"from\s+.*presentation\s+import", "Domain layer illegally imports presentation module"),
        ]

        for path, code in manifest.items():
            path_lower = path.lower()
            is_domain_file = any(re.search(pat, path_lower) for pat in domain_patterns)

            if is_domain_file and code:
                lines = code.splitlines()
                for line_idx, line in enumerate(lines, start=1):
                    for pattern, msg in forbidden_in_domain:
                        if re.search(pattern, line, re.IGNORECASE):
                            violations_count += 1
                            diagnostics.append(
                                QualityDiagnostic(
                                    severity=DiagnosticSeverity.ERROR,
                                    rule_id="ARCH-ILLEGAL-LAYER-COUPLING",
                                    message=f"{msg}: '{line.strip()}'",
                                    file=path,
                                    line=line_idx
                                )
                            )

            # 2. Check for database/SQL statements placed directly inside domain entity models
            is_domain_model = "domain/models/" in path_lower or "core/entities/" in path_lower
            if is_domain_model and code:
                raw_sql_patterns = [r"SELECT\s+.*\s+FROM", r"INSERT\s+INTO", r"UPDATE\s+.*\s+SET", r"DELETE\s+FROM"]
                for pattern in raw_sql_patterns:
                    if re.search(pattern, code, re.IGNORECASE):
                        violations_count += 1
                        diagnostics.append(
                            QualityDiagnostic(
                                severity=DiagnosticSeverity.ERROR,
                                rule_id="ARCH-DB-LOGIC-IN-DOMAIN",
                                message="Database SQL query embedded directly inside domain model file.",
                                file=path
                            )
                        )
                        break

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
                "clean_architecture_violations": violations_count,
                "layer_boundary_pass": not has_blocking
            }
        )

    def validate_architecture_coupling(self, manifest: Dict[str, str]) -> Dict[str, Any]:
        """Backward compatibility wrapper for legacy callers."""
        audit_res = self.validate(manifest)
        return {
            "clean_architecture_violations": len(audit_res.diagnostics),
            "valid": audit_res.accepted
        }
