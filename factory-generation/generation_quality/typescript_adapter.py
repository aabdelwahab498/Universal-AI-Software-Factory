"""
NestJS / TypeScript Stack Quality Adapter (v0.19.1)
Part of Factory Generation Engine Quality Pipeline.

Performs truthful, stack-specific quality validation for NestJS / TypeScript applications:
1. Structural checks (main.ts entrypoint, package.json, tsconfig.json, NestFactory bootstrap).
2. Static SAST pattern checks (dangerous eval, Function constructor, child_process execution).
3. Real TypeScript compiler verification (`tsc --noEmit`) if toolchain is available, with explicit `NOT_EVALUATED` fallback when absent.
"""

from __future__ import annotations
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, Any, List, Optional

from generation_quality.base_adapter import BaseStackQualityAdapter
from generation_quality.quality_contract import (
    QualityAuditResult,
    QualityDiagnostic,
    QualityStatus,
    DiagnosticSeverity,
)


class NestJSQualityAdapter(BaseStackQualityAdapter):
    """
    Quality adapter for NestJS / TypeScript generated backends and applications.
    Evaluates generated TypeScript manifests against language, framework, and security rules.
    """

    adapter_name: str = "nestjs_typescript_adapter"
    supported_languages: List[str] = ["typescript", "ts"]
    supported_frameworks: List[str] = [
        "nestjs",
        "nest",
        "express",
        "node",
        "typescript",
    ]

    def __init__(self, tsc_timeout_seconds: int = 30) -> None:
        super().__init__()
        self.tsc_timeout_seconds = tsc_timeout_seconds

    def supports(self, context: Any) -> bool:
        """
        Determines whether this adapter supports the given generation context.
        """
        if not context:
            return False

        lang = str(getattr(context, "language", "")).lower()
        if lang in self.supported_languages:
            return True

        b_fw = str(getattr(context, "backend_framework", "")).lower()
        f_fw = str(getattr(context, "frontend_framework", "")).lower()
        if any(fw in self.supported_frameworks for fw in (b_fw, f_fw)):
            return True

        metadata = getattr(context, "metadata", {}) or {}
        if isinstance(metadata, dict):
            stack_str = str(metadata.get("stack", "")).lower()
            if any(s in stack_str for s in ("nestjs", "nest", "typescript", "node")):
                return True

        return False

    def validate(
        self,
        manifest: Dict[str, str],
        context: Optional[Any] = None
    ) -> QualityAuditResult:
        """
        Evaluates a NestJS / TypeScript generated artifact manifest.
        Does NOT mutate input manifest or context.
        """
        diagnostics: List[QualityDiagnostic] = []
        summary: Dict[str, Any] = {
            "total_files": len(manifest),
            "typescript_files": 0,
            "tsc_status": "NOT_EVALUATED",
            "security_clean": True,
        }

        if not manifest:
            diagnostics.append(
                QualityDiagnostic(
                    rule_id="TS-EMPTY-MANIFEST",
                    severity=DiagnosticSeverity.CRITICAL,
                    message="TypeScript quality adapter received an empty artifact manifest.",
                    file=None,
                )
            )
            return QualityAuditResult(
                status=QualityStatus.FAIL,
                language="typescript",
                framework="nestjs",
                diagnostics=diagnostics,
                checks_summary=summary,
            )

        ts_files = {p: c for p, c in manifest.items() if p.endswith(".ts") or p.endswith(".tsx")}
        summary["typescript_files"] = len(ts_files)

        # 1. Structural Validation
        has_main = any(
            Path(p).name in ("main.ts", "index.ts", "app.ts", "server.ts")
            for p in ts_files
        )
        if not has_main and ts_files:
            diagnostics.append(
                QualityDiagnostic(
                    rule_id="TS-MISSING-MAIN",
                    severity=DiagnosticSeverity.WARNING,
                    message="TypeScript manifest missing standard entry point (src/main.ts / index.ts).",
                    file=None,
                )
            )

        has_pkg = "package.json" in manifest
        if not has_pkg:
            diagnostics.append(
                QualityDiagnostic(
                    rule_id="TS-MISSING-PACKAGE-JSON",
                    severity=DiagnosticSeverity.WARNING,
                    message="TypeScript manifest missing package.json dependency file.",
                    file=None,
                )
            )

        has_tsconfig = "tsconfig.json" in manifest
        if not has_tsconfig:
            diagnostics.append(
                QualityDiagnostic(
                    rule_id="TS-MISSING-TSCONFIG",
                    severity=DiagnosticSeverity.WARNING,
                    message="TypeScript manifest missing tsconfig.json compiler configuration.",
                    file=None,
                )
            )

        has_nest = any(
            "NestFactory" in content or "@Module" in content or "@Controller" in content
            for content in ts_files.values()
        )
        if ts_files and not has_nest:
            diagnostics.append(
                QualityDiagnostic(
                    rule_id="TS-MISSING-NEST-BOOTSTRAP",
                    severity=DiagnosticSeverity.WARNING,
                    message="No NestFactory bootstrap or NestJS decorators (@Module, @Controller) found in source files.",
                    file=None,
                )
            )

        # 2. Static SAST Security Checks
        for path, content in ts_files.items():
            if "eval(" in content or "Function(" in content:
                summary["security_clean"] = False
                diagnostics.append(
                    QualityDiagnostic(
                        rule_id="TS-DANGEROUS-EVAL",
                        severity=DiagnosticSeverity.ERROR,
                        message=f"Potentially dangerous eval() or Function constructor detected in '{path}'.",
                        file=path,
                    )
                )
            if "child_process" in content and ("exec(" in content or "execSync(" in content or "spawn(" in content):
                summary["security_clean"] = False
                diagnostics.append(
                    QualityDiagnostic(
                        rule_id="TS-DANGEROUS-CHILD-PROCESS",
                        severity=DiagnosticSeverity.ERROR,
                        message=f"Potentially dangerous child_process execution detected in '{path}'.",
                        file=path,
                    )
                )

        # 3. Real TypeScript Compiler Verification (if tsc CLI is available)
        tsc_exe = shutil.which("tsc")
        if tsc_exe and ts_files:
            summary["tsc_status"] = self._execute_tsc_build(manifest, diagnostics)
        else:
            summary["tsc_status"] = "NOT_EVALUATED"
            diagnostics.append(
                QualityDiagnostic(
                    rule_id="TS-COMPILER-UNAVAILABLE",
                    severity=DiagnosticSeverity.INFO,
                    message="TypeScript compiler CLI (tsc) unavailable on PATH; static compilation check skipped (NOT_EVALUATED).",
                    file=None,
                )
            )

        # 4. Overall Status Determination
        has_errors = any(
            d.severity in (DiagnosticSeverity.CRITICAL, DiagnosticSeverity.ERROR)
            for d in diagnostics
        )
        if has_errors:
            overall_status = QualityStatus.FAIL
        else:
            overall_status = QualityStatus.PASS

        return QualityAuditResult(
            status=overall_status,
            language=getattr(context, "language", "typescript") if context else "typescript",
            framework=getattr(context, "backend_framework", "nestjs") if context else "nestjs",
            diagnostics=diagnostics,
            checks_summary=summary,
        )

    def _execute_tsc_build(
        self,
        manifest: Dict[str, str],
        diagnostics: List[QualityDiagnostic]
    ) -> str:
        """
        Executes 'tsc --noEmit' inside an isolated temporary workspace.
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            for rel_path, content in manifest.items():
                full_path = Path(temp_dir) / rel_path
                full_path.parent.mkdir(parents=True, exist_ok=True)
                full_path.write_text(content, encoding="utf-8")

            try:
                proc = subprocess.run(
                    ["tsc", "--noEmit"],
                    cwd=temp_dir,
                    capture_output=True,
                    text=True,
                    timeout=self.tsc_timeout_seconds,
                )
                if proc.returncode == 0:
                    diagnostics.append(
                        QualityDiagnostic(
                            rule_id="TS-BUILD-SUCCESS",
                            severity=DiagnosticSeverity.INFO,
                            message="TypeScript compilation (tsc --noEmit) completed with 0 errors.",
                            file=None,
                        )
                    )
                    return "PASS"
                else:
                    snippet = (proc.stdout or proc.stderr or "")[:1500]
                    diagnostics.append(
                        QualityDiagnostic(
                            rule_id="TS-BUILD-FAILED",
                            severity=DiagnosticSeverity.ERROR,
                            message=f"TypeScript compilation failed with exit code {proc.returncode}.",
                            file=None,
                            metadata={"output": snippet},
                        )
                    )
                    return "FAIL"
            except subprocess.TimeoutExpired:
                diagnostics.append(
                    QualityDiagnostic(
                        rule_id="TS-BUILD-TIMEOUT",
                        severity=DiagnosticSeverity.ERROR,
                        message=f"TypeScript build execution timed out after {self.tsc_timeout_seconds}s.",
                        file=None,
                    )
                )
                return "TIMEOUT"
            except Exception as e:
                diagnostics.append(
                    QualityDiagnostic(
                        rule_id="TS-BUILD-ERROR",
                        severity=DiagnosticSeverity.ERROR,
                        message=f"TypeScript build process error: {str(e)}",
                        file=None,
                    )
                )
                return "ERROR"
