"""
C# / ASP.NET Core Stack Quality Adapter (v0.19.1)
Evaluates generated C# and ASP.NET Core artifacts for structural validity, project requirements,
dangerous patterns, and real controlled dotnet build verification when toolchain is available.
"""

from __future__ import annotations
import os
import shutil
import subprocess
import tempfile
import time
from typing import Dict, Any, List, Optional, Tuple

from .base_adapter import BaseStackQualityAdapter
from .quality_contract import (
    QualityAuditResult,
    QualityStatus,
    QualityDiagnostic,
    DiagnosticSeverity,
)


class CSharpQualityAdapter(BaseStackQualityAdapter):
    """
    Quality verification adapter for C# and ASP.NET Core target stacks.
    """

    def __init__(self, enable_build_verification: bool = True, build_timeout_seconds: int = 60):
        self.enable_build_verification = enable_build_verification
        self.build_timeout_seconds = build_timeout_seconds

    @property
    def adapter_name(self) -> str:
        return "csharp_aspnetcore_adapter"

    @property
    def supported_languages(self) -> List[str]:
        return ["csharp", "cs"]

    @property
    def supported_frameworks(self) -> List[str]:
        return ["aspnet", "aspnetcore", "asp.net", "asp.net core", "dotnet", "csharp"]

    def supports(self, context: Any) -> bool:
        """
        Determines whether this adapter supports the target context or manifest.
        Matches language, framework, or metadata against supported C# / ASP.NET targets.
        """
        if context is None:
            return False

        lang = getattr(context, "language", "").lower()
        backend_fw = getattr(context, "backend_framework", "").lower()
        frontend_fw = getattr(context, "frontend_framework", "").lower()

        if lang in [l.lower() for l in self.supported_languages]:
            return True

        if backend_fw in [f.lower() for f in self.supported_frameworks]:
            return True

        if frontend_fw in [f.lower() for f in self.supported_frameworks]:
            return True

        meta = getattr(context, "metadata", {}) or {}
        stack_signal = str(meta.get("stack", "") or meta.get("target_stack", "")).lower()
        if any(s in stack_signal for s in ["csharp", "dotnet", "aspnet"]):
            return True

        return False

    def validate(self, manifest: Dict[str, str], context: Any) -> QualityAuditResult:
        """
        Validates C# / ASP.NET Core generated artifacts without mutating input manifest.
        Returns canonical QualityAuditResult.
        """
        diagnostics: List[QualityDiagnostic] = []

        if not manifest:
            diagnostics.append(
                QualityDiagnostic(
                    severity=DiagnosticSeverity.CRITICAL,
                    rule_id="CS-EMPTY-MANIFEST",
                    message="C# manifest is empty. No files provided for verification."
                )
            )
            return QualityAuditResult(
                status=QualityStatus.FAIL,
                language=getattr(context, "language", "csharp") if context else "csharp",
                framework=getattr(context, "backend_framework", "aspnetcore") if context else "aspnetcore",
                diagnostics=diagnostics,
                checks_summary={"adapter": self.adapter_name, "build_evaluated": False}
            )

        # 1. Structural Project Validation
        csproj_files = [p for p in manifest.keys() if p.lower().endswith(".csproj")]
        cs_files = [p for p in manifest.keys() if p.lower().endswith(".cs")]
        program_cs_files = [p for p in cs_files if os.path.basename(p).lower() == "program.cs"]

        # Check required .csproj artifact
        if not csproj_files:
            diagnostics.append(
                QualityDiagnostic(
                    severity=DiagnosticSeverity.ERROR,
                    rule_id="CS-MISSING-CSPROJ",
                    message="C# ASP.NET Core project manifest does not contain a .csproj project file."
                )
            )

        # Check required Program.cs artifact (if C# project has source files)
        if cs_files and not program_cs_files:
            diagnostics.append(
                QualityDiagnostic(
                    severity=DiagnosticSeverity.WARNING,
                    rule_id="CS-MISSING-PROGRAM",
                    message="C# ASP.NET Core project manifest does not contain a Program.cs entry point file."
                )
            )

        # Check for malformed or duplicate project files
        if len(csproj_files) > 1:
            diagnostics.append(
                QualityDiagnostic(
                    severity=DiagnosticSeverity.WARNING,
                    rule_id="CS-MULTIPLE-CSPROJ",
                    message=f"Multiple .csproj project files detected in manifest: {csproj_files}"
                )
            )

        # 2. Static C# Code Sanity & Dangerous Constructs
        for file_path, content in manifest.items():
            if file_path.lower().endswith(".cs") and content:
                self._inspect_csharp_file(file_path, content, diagnostics)

        # 3. Real Dotnet Build Verification
        build_evaluated = False
        build_status = QualityStatus.PASS
        dotnet_cli = shutil.which("dotnet")

        if self.enable_build_verification:
            if not dotnet_cli:
                diagnostics.append(
                    QualityDiagnostic(
                        severity=DiagnosticSeverity.INFO,
                        rule_id="CS-COMPILER-UNAVAILABLE",
                        message="dotnet CLI toolchain is not available on system PATH. Controlled build verification skipped."
                    )
                )
                build_status = QualityStatus.NOT_EVALUATED
            elif not csproj_files:
                diagnostics.append(
                    QualityDiagnostic(
                        severity=DiagnosticSeverity.INFO,
                        rule_id="CS-BUILD-SKIPPED-NO-CSPROJ",
                        message="dotnet build verification skipped because no .csproj file was found in manifest."
                    )
                )
                build_status = QualityStatus.NOT_EVALUATED
            else:
                build_evaluated = True
                build_diag, build_status = self._execute_dotnet_build(manifest, csproj_files[0], dotnet_cli)
                if build_diag:
                    diagnostics.append(build_diag)

        # 4. Overall Acceptance & Status Determination
        has_blocking = any(d.severity in (DiagnosticSeverity.CRITICAL, DiagnosticSeverity.ERROR) for d in diagnostics)
        has_warnings = any(d.severity == DiagnosticSeverity.WARNING for d in diagnostics)

        if has_blocking:
            overall_status = QualityStatus.FAIL
        elif build_status == QualityStatus.NOT_EVALUATED:
            overall_status = QualityStatus.NOT_EVALUATED if not has_warnings else QualityStatus.WARNING
        elif has_warnings:
            overall_status = QualityStatus.WARNING
        else:
            overall_status = QualityStatus.PASS

        summary = {
            "adapter": self.adapter_name,
            "csproj_count": len(csproj_files),
            "cs_file_count": len(cs_files),
            "build_evaluated": build_evaluated,
            "build_status": build_status.value if isinstance(build_status, QualityStatus) else str(build_status),
        }

        return QualityAuditResult(
            status=overall_status,
            language=getattr(context, "language", "csharp") if context else "csharp",
            framework=getattr(context, "backend_framework", "aspnetcore") if context else "aspnetcore",
            diagnostics=diagnostics,
            checks_summary=summary
        )

    def _inspect_csharp_file(self, file_path: str, content: str, diagnostics: List[QualityDiagnostic]) -> None:
        """Performs static pattern checks on a C# file."""
        open_braces = content.count("{")
        close_braces = content.count("}")
        if abs(open_braces - close_braces) > 3:
            diagnostics.append(
                QualityDiagnostic(
                    severity=DiagnosticSeverity.WARNING,
                    rule_id="CS-SYNTAX-UNBALANCED-BRACES",
                    message=f"Possible unbalanced curly braces in '{file_path}' (open: {open_braces}, close: {close_braces}).",
                    file=file_path
                )
            )

        if "Process.Start(" in content or "System.Diagnostics.Process.Start(" in content:
            diagnostics.append(
                QualityDiagnostic(
                    severity=DiagnosticSeverity.ERROR,
                    rule_id="CS-DANGEROUS-PROCESS-START",
                    message=f"Dangerous System.Diagnostics.Process.Start invocation detected in '{file_path}'.",
                    file=file_path
                )
            )

        if "[DllImport(" in content:
            diagnostics.append(
                QualityDiagnostic(
                    severity=DiagnosticSeverity.WARNING,
                    rule_id="CS-PINVOKE-UNMANAGED",
                    message=f"Native P/Invoke [DllImport] declaration detected in '{file_path}'.",
                    file=file_path
                )
            )

    def _execute_dotnet_build(
        self,
        manifest: Dict[str, str],
        main_csproj: str,
        dotnet_cli: str
    ) -> Tuple[Optional[QualityDiagnostic], QualityStatus]:
        """
        Executes a real controlled `dotnet build` in an isolated temporary workspace.
        Does not mutate manifest or repository.
        """
        start_time = time.time()
        with tempfile.TemporaryDirectory() as temp_dir:
            for rel_path, file_content in manifest.items():
                full_path = os.path.join(temp_dir, rel_path)
                os.makedirs(os.path.dirname(full_path), exist_ok=True)
                with open(full_path, "w", encoding="utf-8") as f:
                    f.write(file_content or "")

            proj_dir = os.path.dirname(os.path.join(temp_dir, main_csproj)) or temp_dir

            try:
                proc = subprocess.run(
                    [dotnet_cli, "build", "--no-incremental"],
                    cwd=proj_dir,
                    capture_output=True,
                    text=True,
                    timeout=self.build_timeout_seconds
                )
                duration = time.time() - start_time

                if proc.returncode == 0:
                    diag = QualityDiagnostic(
                        severity=DiagnosticSeverity.INFO,
                        rule_id="CS-BUILD-SUCCESS",
                        message=f"dotnet build succeeded in {duration:.2f}s."
                    )
                    return diag, QualityStatus.PASS
                else:
                    stdout_snippet = (proc.stdout or "")[:1500]
                    stderr_snippet = (proc.stderr or "")[:1500]
                    err_msg = f"dotnet build failed (exit code {proc.returncode}).\nSTDOUT:\n{stdout_snippet}\nSTDERR:\n{stderr_snippet}"
                    diag = QualityDiagnostic(
                        severity=DiagnosticSeverity.ERROR,
                        rule_id="CS-BUILD-FAILED",
                        message=err_msg,
                        file=main_csproj,
                        metadata={
                            "exit_code": proc.returncode,
                            "stdout": stdout_snippet,
                            "stderr": stderr_snippet,
                            "duration_seconds": round(duration, 2)
                        }
                    )
                    return diag, QualityStatus.FAIL

            except subprocess.TimeoutExpired:
                duration = time.time() - start_time
                diag = QualityDiagnostic(
                    severity=DiagnosticSeverity.ERROR,
                    rule_id="CS-BUILD-TIMEOUT",
                    message=f"dotnet build timed out after {self.build_timeout_seconds} seconds.",
                    file=main_csproj,
                    metadata={"timeout_seconds": self.build_timeout_seconds, "duration_seconds": round(duration, 2)}
                )
                return diag, QualityStatus.FAIL
            except Exception as ex:
                diag = QualityDiagnostic(
                    severity=DiagnosticSeverity.ERROR,
                    rule_id="CS-BUILD-EXECUTION-ERROR",
                    message=f"Unexpected error executing dotnet build: {str(ex)}",
                    file=main_csproj
                )
                return diag, QualityStatus.FAIL
