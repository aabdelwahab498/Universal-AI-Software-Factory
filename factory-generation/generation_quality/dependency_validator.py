"""
Dependency Validator (v0.19.1)
Validates third-party package dependency specifications, duplicate declarations,
unpinned versions, and explicitly reports unevaluated CVE vulnerability scanning status.
"""

from typing import Dict, Any, List, Optional
import re
from .quality_contract import QualityAuditResult, QualityStatus, QualityDiagnostic, DiagnosticSeverity


class DependencyValidator:
    """
    Validates package manifest dependencies and specifiers deterministically.
    """

    def validate(self, manifest: Dict[str, str], context: Optional[Any] = None) -> QualityAuditResult:
        """
        Performs dependency manifest structural validation.
        """
        diagnostics: List[QualityDiagnostic] = []
        parsed_dependencies: List[Dict[str, str]] = []

        # 1. Parse dependencies from manifest files
        for path, code in manifest.items():
            if not code:
                continue

            filename = path.lower()

            # requirements.txt
            if filename.endswith("requirements.txt"):
                for line_idx, line in enumerate(code.splitlines(), start=1):
                    line_str = line.strip()
                    if line_str and not line_str.startswith("#"):
                        parts = re.split(r"==|>=|<=|~=|>|<", line_str)
                        pkg_name = parts[0].strip()
                        ver = line_str[len(pkg_name):].strip()
                        parsed_dependencies.append({"name": pkg_name, "version": ver, "file": path, "line": line_idx})

            # package.json
            elif filename.endswith("package.json"):
                # Simple extraction of "dependencies": { "pkg": "ver" }
                dep_matches = re.findall(r'"([^"]+)":\s*"([^"]+)"', code)
                for pkg_name, ver in dep_matches:
                    if pkg_name not in ("name", "version", "description", "main", "scripts", "license"):
                        parsed_dependencies.append({"name": pkg_name, "version": ver, "file": path, "line": 1})

        # Check explicit context dependencies if provided
        ctx_deps = getattr(context, "dependencies", []) if context else []
        for dep_item in ctx_deps:
            if isinstance(dep_item, str):
                parsed_dependencies.append({"name": dep_item, "version": "", "file": "context", "line": 1})

        # 2. Check for duplicate or conflicting dependencies
        seen_packages: Dict[str, Dict[str, Any]] = {}
        for dep in parsed_dependencies:
            name_lower = dep["name"].lower()
            if name_lower in seen_packages:
                prev = seen_packages[name_lower]
                if dep["version"] and prev["version"] and dep["version"] != prev["version"]:
                    diagnostics.append(
                        QualityDiagnostic(
                            severity=DiagnosticSeverity.ERROR,
                            rule_id="DEP-DUPLICATE-CONFLICT",
                            message=f"Conflicting version declarations for package '{dep['name']}': '{dep['version']}' vs '{prev['version']}'.",
                            file=dep["file"],
                            line=dep.get("line")
                        )
                    )
            else:
                seen_packages[name_lower] = dep

        # 3. Check for unpinned/wildcard dependency versions
        for dep in parsed_dependencies:
            ver = dep["version"]
            clean_ver = re.sub(r"^[=~><\s]+", "", ver)
            if clean_ver in ("*", "latest", "0.0.0") or ver.startswith(">=") or ver in ("==*", "*"):
                diagnostics.append(
                    QualityDiagnostic(
                        severity=DiagnosticSeverity.WARNING,
                        rule_id="DEP-UNPINNED-VERSION",
                        message=f"Package '{dep['name']}' has unpinned version specifier '{ver}'. Pinning exact versions is recommended.",
                        file=dep["file"],
                        line=dep.get("line")
                    )
                )

        # 4. Mandatory Explicit CVE Unevaluated Notice
        diagnostics.append(
            QualityDiagnostic(
                severity=DiagnosticSeverity.INFO,
                rule_id="DEP-CVE-NOT-EVALUATED",
                message="CVE Vulnerability Database scanning is NOT_EVALUATED in local environment. Structure validated."
            )
        )

        has_blocking = any(d.severity in (DiagnosticSeverity.CRITICAL, DiagnosticSeverity.ERROR) for d in diagnostics)
        has_warnings = any(d.severity == DiagnosticSeverity.WARNING for d in diagnostics)

        if has_blocking:
            status = QualityStatus.FAIL
        elif has_warnings:
            status = QualityStatus.WARNING
        else:
            status = QualityStatus.NOT_EVALUATED  # Truthful status reflecting unevaluated CVE database scan

        return QualityAuditResult(
            status=status,
            diagnostics=diagnostics,
            checks_summary={
                "total_dependencies": len(parsed_dependencies),
                "unique_packages": len(seen_packages),
                "cve_database_evaluated": False,
                "cve_status": "NOT_EVALUATED"
            }
        )

    def validate_dependencies(self, dependencies: List[str]) -> Dict[str, Any]:
        """Backward compatibility wrapper for legacy callers."""
        manifest_stub = {"requirements.txt": "\n".join(dependencies)}
        audit_res = self.validate(manifest_stub)
        blocking_diags = [d for d in audit_res.diagnostics if d.severity in (DiagnosticSeverity.CRITICAL, DiagnosticSeverity.ERROR)]

        return {
            "total_dependencies": len(dependencies),
            "vulnerable_packages": [],
            "cve_evaluation_status": "NOT_EVALUATED",
            "status": "FAIL" if len(blocking_diags) > 0 else "NOT_EVALUATED"
        }
