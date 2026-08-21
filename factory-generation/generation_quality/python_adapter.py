"""
Python / FastAPI Stack Quality Adapter (v0.19.1)
Part of Factory Generation Engine Quality Pipeline.

Performs truthful, stack-specific quality validation for Python / FastAPI applications:
1. Structural checks (entry point, dependency manifests, FastAPI app instance).
2. Static SAST pattern checks (dangerous exec/eval, shell=True subprocess calls).
3. Real Python AST syntax validation (`ast.parse`).
4. Real Python bytecode compilation (`py_compile.compile`).
5. Optional Ruff linting verification (`ruff check`) if toolchain is available, with explicit `NOT_EVALUATED` fallback when absent.
"""

from __future__ import annotations
import ast
import os
import py_compile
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


class PythonQualityAdapter(BaseStackQualityAdapter):
    """
    Quality adapter for Python / FastAPI generated backends.
    Evaluates generated Python manifests against language, framework, and security rules.
    """

    adapter_name: str = "python_fastapi_adapter"
    supported_languages: List[str] = ["python", "py"]
    supported_frameworks: List[str] = [
        "fastapi",
        "python",
        "uvicorn",
        "pydantic",
        "starlette",
    ]

    def __init__(self, ruff_timeout_seconds: int = 30) -> None:
        super().__init__()
        self.ruff_timeout_seconds = ruff_timeout_seconds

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
            if any(s in stack_str for s in ("python", "fastapi", "uvicorn")):
                return True

        return False

    def validate(
        self,
        manifest: Dict[str, str],
        context: Optional[Any] = None
    ) -> QualityAuditResult:
        """
        Evaluates a Python / FastAPI generated artifact manifest.
        Does NOT mutate input manifest or context.
        """
        diagnostics: List[QualityDiagnostic] = []
        summary: Dict[str, Any] = {
            "total_files": len(manifest),
            "python_files": 0,
            "ast_syntax_pass": True,
            "compile_pass": True,
            "ruff_status": "NOT_EVALUATED",
            "security_clean": True,
        }

        if not manifest:
            diagnostics.append(
                QualityDiagnostic(
                    rule_id="PY-EMPTY-MANIFEST",
                    severity=DiagnosticSeverity.CRITICAL,
                    message="Python quality adapter received an empty artifact manifest.",
                    file=None,
                )
            )
            return QualityAuditResult(
                status=QualityStatus.FAIL,
                language="python",
                framework="fastapi",
                diagnostics=diagnostics,
                checks_summary=summary,
            )

        py_files = {p: c for p, c in manifest.items() if p.endswith(".py")}
        summary["python_files"] = len(py_files)

        # 1. Structural Validation
        has_main = any(
            Path(p).name in ("main.py", "app.py", "server.py", "application.py")
            for p in py_files
        )
        if not has_main and py_files:
            diagnostics.append(
                QualityDiagnostic(
                    rule_id="PY-MISSING-MAIN",
                    severity=DiagnosticSeverity.WARNING,
                    message="Python manifest missing standard entry point (main.py / app.py).",
                    file=None,
                )
            )

        has_deps = any(
            Path(p).name in ("requirements.txt", "pyproject.toml", "Pipfile", "setup.py")
            for p in manifest
        )
        if not has_deps:
            diagnostics.append(
                QualityDiagnostic(
                    rule_id="PY-MISSING-DEPENDENCIES",
                    severity=DiagnosticSeverity.WARNING,
                    message="Python manifest missing dependency definition file (requirements.txt or pyproject.toml).",
                    file=None,
                )
            )

        has_fastapi = any(
            "FastAPI(" in content or "APIRouter(" in content
            for content in py_files.values()
        )
        if py_files and not has_fastapi:
            diagnostics.append(
                QualityDiagnostic(
                    rule_id="PY-FASTAPI-MISSING-INSTANCE",
                    severity=DiagnosticSeverity.WARNING,
                    message="No FastAPI application instance or APIRouter found in Python source files.",
                    file=None,
                )
            )

        # 2. Static SAST Security Checks
        for path, content in py_files.items():
            if "eval(" in content or "exec(" in content:
                summary["security_clean"] = False
                diagnostics.append(
                    QualityDiagnostic(
                        rule_id="PY-DANGEROUS-EXEC-EVAL",
                        severity=DiagnosticSeverity.ERROR,
                        message=f"Potentially dangerous exec() or eval() call detected in '{path}'.",
                        file=path,
                    )
                )
            if "shell=True" in content or "os.system(" in content:
                summary["security_clean"] = False
                diagnostics.append(
                    QualityDiagnostic(
                        rule_id="PY-DANGEROUS-SUBPROCESS-SHELL",
                        severity=DiagnosticSeverity.ERROR,
                        message=f"Potentially dangerous shell execution (shell=True or os.system) in '{path}'.",
                        file=path,
                    )
                )

        # 3. Real AST Syntax & Compile Verification
        for path, content in py_files.items():
            # AST Parse
            try:
                ast.parse(content, filename=path)
            except SyntaxError as syn_err:
                summary["ast_syntax_pass"] = False
                diagnostics.append(
                    QualityDiagnostic(
                        rule_id="PY-SYNTAX-ERROR",
                        severity=DiagnosticSeverity.ERROR,
                        message=f"Python AST syntax error in '{path}' line {syn_err.lineno}: {syn_err.msg}",
                        file=path,
                        line=syn_err.lineno,
                    )
                )

        # 4. Bytecode Compilation Verification in isolated tempdir
        if py_files and summary["ast_syntax_pass"]:
            with tempfile.TemporaryDirectory() as temp_dir:
                for rel_path, content in py_files.items():
                    full_path = Path(temp_dir) / rel_path
                    full_path.parent.mkdir(parents=True, exist_ok=True)
                    full_path.write_text(content, encoding="utf-8")

                    try:
                        py_compile.compile(str(full_path), doraise=True)
                    except py_compile.PyCompileError as compile_err:
                        summary["compile_pass"] = False
                        diagnostics.append(
                            QualityDiagnostic(
                                rule_id="PY-COMPILE-FAILED",
                                severity=DiagnosticSeverity.ERROR,
                                message=f"Python bytecode compilation failed for '{rel_path}': {compile_err.msg}",
                                file=rel_path,
                            )
                        )

        # 5. Optional Ruff Toolchain Verification
        ruff_exe = shutil.which("ruff")
        if ruff_exe and py_files:
            summary["ruff_status"] = self._execute_ruff_check(py_files, diagnostics)
        else:
            summary["ruff_status"] = "NOT_EVALUATED"
            diagnostics.append(
                QualityDiagnostic(
                    rule_id="PY-RUFF-UNAVAILABLE",
                    severity=DiagnosticSeverity.INFO,
                    message="Ruff linter CLI toolchain unavailable on PATH; static lint evaluation skipped (NOT_EVALUATED).",
                    file=None,
                )
            )

        # 6. Overall Status Determination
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
            language=getattr(context, "language", "python") if context else "python",
            framework=getattr(context, "backend_framework", "fastapi") if context else "fastapi",
            diagnostics=diagnostics,
            checks_summary=summary,
        )

    def _execute_ruff_check(
        self,
        py_files: Dict[str, str],
        diagnostics: List[QualityDiagnostic]
    ) -> str:
        """
        Executes 'ruff check' inside an isolated temporary workspace.
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            for rel_path, content in py_files.items():
                full_path = Path(temp_dir) / rel_path
                full_path.parent.mkdir(parents=True, exist_ok=True)
                full_path.write_text(content, encoding="utf-8")

            try:
                proc = subprocess.run(
                    ["ruff", "check", "--no-cache", "."],
                    cwd=temp_dir,
                    capture_output=True,
                    text=True,
                    timeout=self.ruff_timeout_seconds,
                )
                if proc.returncode == 0:
                    diagnostics.append(
                        QualityDiagnostic(
                            rule_id="PY-RUFF-SUCCESS",
                            severity=DiagnosticSeverity.INFO,
                            message="Ruff linter static check completed with 0 errors.",
                            file=None,
                        )
                    )
                    return "PASS"
                else:
                    snippet = (proc.stdout or proc.stderr or "")[:1500]
                    diagnostics.append(
                        QualityDiagnostic(
                            rule_id="PY-RUFF-FAILED",
                            severity=DiagnosticSeverity.WARNING,
                            message=f"Ruff linter reported issues (code {proc.returncode}).",
                            file=None,
                            metadata={"output": snippet},
                        )
                    )
                    return "WARNING"
            except subprocess.TimeoutExpired:
                diagnostics.append(
                    QualityDiagnostic(
                        rule_id="PY-RUFF-TIMEOUT",
                        severity=DiagnosticSeverity.WARNING,
                        message=f"Ruff linter execution timed out after {self.ruff_timeout_seconds}s.",
                        file=None,
                    )
                )
                return "TIMEOUT"
            except Exception as e:
                diagnostics.append(
                    QualityDiagnostic(
                        rule_id="PY-RUFF-ERROR",
                        severity=DiagnosticSeverity.WARNING,
                        message=f"Ruff linter execution error: {str(e)}",
                        file=None,
                    )
                )
                return "ERROR"
