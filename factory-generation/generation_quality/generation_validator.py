"""
Generation Validator (v0.19.1)
Validates repository manifest completeness, artifact path validity, path collisions,
non-empty file constraints, and essential file presence deterministically.
"""

from typing import Dict, Any, List, Optional
from pathlib import Path
from .quality_contract import QualityAuditResult, QualityStatus, QualityDiagnostic, DiagnosticSeverity


class GenerationValidator:
    """
    Validates generated repository manifest integrity and essential file presence.
    """

    def validate(self, manifest: Dict[str, str], context: Optional[Any] = None) -> QualityAuditResult:
        """
        Performs deterministic manifest validation emitting structured diagnostics.
        """
        diagnostics: List[QualityDiagnostic] = []

        # 1. Check for empty manifest
        if not manifest or len(manifest) == 0:
            diagnostics.append(
                QualityDiagnostic(
                    severity=DiagnosticSeverity.CRITICAL,
                    rule_id="GEN-EMPTY-MANIFEST",
                    message="Generated manifest is completely empty."
                )
            )
            return QualityAuditResult(
                status=QualityStatus.FAIL,
                diagnostics=diagnostics,
                checks_summary={"manifest_empty": True}
            )

        # Track seen paths for case-insensitive collision checks
        seen_paths_lower: Dict[str, str] = {}

        for path, code in manifest.items():
            # 2. Path Validity Check
            if not path or not isinstance(path, str) or path.strip() == "":
                diagnostics.append(
                    QualityDiagnostic(
                        severity=DiagnosticSeverity.ERROR,
                        rule_id="GEN-INVALID-PATH",
                        message="Manifest contains an empty or non-string file path key.",
                        file=str(path)
                    )
                )
                continue

            clean_path = path.strip()

            if "\\" in clean_path:
                diagnostics.append(
                    QualityDiagnostic(
                        severity=DiagnosticSeverity.ERROR,
                        rule_id="GEN-INVALID-PATH",
                        message=f"File path '{path}' uses backslashes instead of POSIX forward slashes.",
                        file=path
                    )
                )

            if ".." in clean_path or clean_path.startswith("/"):
                diagnostics.append(
                    QualityDiagnostic(
                        severity=DiagnosticSeverity.ERROR,
                        rule_id="GEN-INVALID-PATH",
                        message=f"File path '{path}' contains directory traversal or absolute root leading slash.",
                        file=path
                    )
                )

            # 3. Path Collision Check
            path_lower = clean_path.lower()
            if path_lower in seen_paths_lower:
                diagnostics.append(
                    QualityDiagnostic(
                        severity=DiagnosticSeverity.ERROR,
                        rule_id="GEN-DUPLICATE-PATH",
                        message=f"Case-insensitive path collision detected between '{path}' and '{seen_paths_lower[path_lower]}'.",
                        file=path
                    )
                )
            else:
                seen_paths_lower[path_lower] = path

            # 4. Non-empty file constraint (excluding Python package markers)
            is_init_py = Path(clean_path).name == "__init__.py"
            if not is_init_py and (code is None or len(code.strip()) == 0):
                diagnostics.append(
                    QualityDiagnostic(
                        severity=DiagnosticSeverity.ERROR,
                        rule_id="GEN-EMPTY-FILE",
                        message=f"Generated artifact '{path}' is empty (0 bytes).",
                        file=path
                    )
                )

        # 5. Required File Presence Check
        paths_lower = list(seen_paths_lower.keys())
        has_readme = any("readme" in p for p in paths_lower)
        has_tests = any("test" in p or "spec" in p for p in paths_lower)

        if not has_readme:
            diagnostics.append(
                QualityDiagnostic(
                    severity=DiagnosticSeverity.INFO,
                    rule_id="GEN-MISSING-README",
                    message="Manifest does not contain a README documentation file."
                )
            )

        if not has_tests:
            diagnostics.append(
                QualityDiagnostic(
                    severity=DiagnosticSeverity.INFO,
                    rule_id="GEN-MISSING-TESTS",
                    message="Manifest does not contain any test files."
                )
            )

        # Determine overall status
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
                "total_files": len(manifest),
                "has_readme": has_readme,
                "has_tests": has_tests,
                "has_docker": any("docker" in p for p in paths_lower)
            }
        )

    def validate_repository_completeness(self, manifest: Dict[str, str]) -> Dict[str, Any]:
        """Backward compatibility wrapper for legacy callers."""
        audit_res = self.validate(manifest)
        paths = list(manifest.keys())
        has_readme = any("readme" in p.lower() for p in paths)
        has_tests = any("test" in p.lower() for p in paths)
        has_docker = any("docker" in p.lower() for p in paths)

        return {
            "has_readme": has_readme,
            "has_tests": has_tests,
            "has_docker": has_docker,
            "valid": audit_res.accepted
        }
