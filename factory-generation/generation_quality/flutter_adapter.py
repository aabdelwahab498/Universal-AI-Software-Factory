from __future__ import annotations
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, Any, List

from .base_adapter import BaseStackQualityAdapter
from .quality_contract import (
    QualityAuditResult,
    QualityDiagnostic,
    DiagnosticSeverity,
    QualityStatus,
)


class FlutterQualityAdapter(BaseStackQualityAdapter):
    """Quality adapter for generated Flutter/Dart projects.

    It validates the presence of required files, optionally runs
    `flutter pub get`, `flutter analyze` and `flutter test` when the Flutter
    SDK is available.
    """

    adapter_name: str = "flutter_dart_adapter"
    supported_languages: List[str] = ["dart", "dartlang"]
    supported_frameworks: List[str] = ["flutter"]

    def supports(self, context: Any) -> bool:
        """Return True when the context matches a Flutter/Dart stack.

        Matching criteria (same as other adapters):
        1. ``context.language`` is ``dart`` (case‑insensitive).
        2. ``context.frontend_framework`` is ``flutter`` (case‑insensitive).
        3. The string ``flutter`` appears in ``context.metadata["stack"]``.
        """
        if context is None:
            return False
        lang = getattr(context, "language", "").lower()
        if lang in self.supported_languages:
            return True
        fw = getattr(context, "frontend_framework", "").lower()
        if fw in self.supported_frameworks:
            return True
        metadata = getattr(context, "metadata", {}) or {}
        if isinstance(metadata, dict):
            stack_str = str(metadata.get("stack", "")).lower()
            if "flutter" in stack_str:
                return True
        return False

    def _run_flutter_command(self, args: List[str], cwd: Path, timeout: int = 30) -> subprocess.CompletedProcess:
        """Helper to invoke a flutter command.

        ``args`` should be the list of arguments *excluding* the leading ``flutter``.
        Returns the CompletedProcess object; callers inspect ``returncode`` and
        ``stdout``/``stderr``.
        """
        return subprocess.run(
            ["flutter"] + args,
            cwd=str(cwd),
            capture_output=True,
            text=True,
            timeout=timeout,
        )

    def validate(self, manifest: Dict[str, str], context: Any = None) -> QualityAuditResult:
        # ------------------------------------------------------------------
        # 1. Structural validation – required files must exist in the manifest.
        # ------------------------------------------------------------------
        diagnostics: List[QualityDiagnostic] = []
        summary: Dict[str, Any] = {
            "pubspec_present": False,
            "main_present": False,
            "dart_files_present": False,
            "flutter_analyze_status": "NOT_EVALUATED",
            "flutter_test_status": "NOT_EVALUATED",
        }

        if not manifest:
            diagnostics.append(
                QualityDiagnostic(
                    severity=DiagnosticSeverity.CRITICAL,
                    rule_id="FLUTTER-EMPTY-MANIFEST",
                    message="Flutter quality adapter received an empty artifact manifest.",
                )
            )
            return QualityAuditResult(
                status=QualityStatus.FAIL,
                language="dart",
                framework="flutter",
                diagnostics=diagnostics,
                checks_summary=summary,
            )

        required_keys = {"pubspec.yaml", "lib/main.dart"}
        missing = required_keys - set(manifest.keys())
        if missing:
            for missing_file in missing:
                diagnostics.append(
                    QualityDiagnostic(
                        severity=DiagnosticSeverity.CRITICAL,
                        rule_id="FLUTTER-MISSING-REQUIRED",
                        message=f"Missing required Flutter artifact: {missing_file}",
                        file=missing_file,
                    )
                )
        else:
            summary["pubspec_present"] = True
            summary["main_present"] = True

        dart_files = [p for p in manifest if p.endswith(".dart")]
        if dart_files:
            summary["dart_files_present"] = True
        else:
            diagnostics.append(
                QualityDiagnostic(
                    severity=DiagnosticSeverity.WARNING,
                    rule_id="FLUTTER-NO-DART-FILES",
                    message="Flutter manifest contains no .dart source files.",
                )
            )

        if any(d.severity in (DiagnosticSeverity.CRITICAL, DiagnosticSeverity.ERROR) for d in diagnostics):
            return QualityAuditResult(
                status=QualityStatus.FAIL,
                language="dart",
                framework="flutter",
                diagnostics=diagnostics,
                checks_summary=summary,
            )

        # ------------------------------------------------------------------
        # 2. Prepare temporary project directory.
        # ------------------------------------------------------------------
        with tempfile.TemporaryDirectory() as tmp_dir:
            project_root = Path(tmp_dir)
            for rel_path, content in manifest.items():
                target_path = project_root / rel_path
                target_path.parent.mkdir(parents=True, exist_ok=True)
                target_path.write_text(content, encoding="utf-8")

            flutter_exe = shutil.which("flutter")
            if not flutter_exe:
                diagnostics.append(
                    QualityDiagnostic(
                        severity=DiagnosticSeverity.INFO,
                        rule_id="FLUTTER-SDK-MISSING",
                        message="Flutter SDK not found on PATH; skipping pub get, analysis, and tests.",
                    )
                )
                return QualityAuditResult(
                    status=QualityStatus.PASS,
                    language="dart",
                    framework="flutter",
                    diagnostics=diagnostics,
                    checks_summary=summary,
                )

            # pub get
            try:
                pub_get_res = self._run_flutter_command(["pub", "get"], cwd=project_root)
                if pub_get_res.returncode != 0:
                    diagnostics.append(
                        QualityDiagnostic(
                            severity=DiagnosticSeverity.ERROR,
                            rule_id="FLUTTER-PUB-GET-FAILED",
                            message="`flutter pub get` failed.",
                            metadata={"output": (pub_get_res.stdout or pub_get_res.stderr)[:2000]},
                        )
                    )
            except subprocess.SubprocessError as e:
                diagnostics.append(
                    QualityDiagnostic(
                        severity=DiagnosticSeverity.ERROR,
                        rule_id="FLUTTER-PUB-GET-ERROR",
                        message=str(e),
                    )
                )

            # flutter analyze
            try:
                analyze_res = self._run_flutter_command(["analyze"], cwd=project_root)
                if analyze_res.returncode == 0:
                    summary["flutter_analyze_status"] = "PASS"
                    diagnostics.append(
                        QualityDiagnostic(
                            severity=DiagnosticSeverity.INFO,
                            rule_id="FLUTTER-ANALYZE-PASS",
                            message="Flutter static analysis passed.",
                        )
                    )
                else:
                    summary["flutter_analyze_status"] = "FAIL"
                    diagnostics.append(
                        QualityDiagnostic(
                            severity=DiagnosticSeverity.ERROR,
                            rule_id="FLUTTER-ANALYZE-FAIL",
                            message="Flutter static analysis reported issues.",
                            metadata={"output": (analyze_res.stdout or analyze_res.stderr)[:2000]},
                        )
                    )
            except subprocess.TimeoutExpired:
                summary["flutter_analyze_status"] = "TIMEOUT"
                diagnostics.append(
                    QualityDiagnostic(
                        severity=DiagnosticSeverity.WARNING,
                        rule_id="FLUTTER-ANALYZE-TIMEOUT",
                        message="Flutter analysis timed out after 30 seconds.",
                    )
                )
            except Exception as e:
                summary["flutter_analyze_status"] = "ERROR"
                diagnostics.append(
                    QualityDiagnostic(
                        severity=DiagnosticSeverity.WARNING,
                        rule_id="FLUTTER-ANALYZE-ERROR",
                        message=str(e),
                    )
                )

            # flutter test (optional)
            has_test_dep = "flutter_test" in manifest.get("pubspec.yaml", "")
            if has_test_dep:
                try:
                    test_res = self._run_flutter_command(["test"], cwd=project_root)
                    if test_res.returncode == 0:
                        summary["flutter_test_status"] = "PASS"
                        diagnostics.append(
                            QualityDiagnostic(
                                severity=DiagnosticSeverity.INFO,
                                rule_id="FLUTTER-TEST-PASS",
                                message="Flutter unit tests passed.",
                            )
                        )
                    else:
                        summary["flutter_test_status"] = "FAIL"
                        diagnostics.append(
                            QualityDiagnostic(
                                severity=DiagnosticSeverity.ERROR,
                                rule_id="FLUTTER-TEST-FAIL",
                                message="Flutter unit tests failed.",
                                metadata={"output": (test_res.stdout or test_res.stderr)[:2000]},
                            )
                        )
                except subprocess.TimeoutExpired:
                    summary["flutter_test_status"] = "TIMEOUT"
                    diagnostics.append(
                        QualityDiagnostic(
                            severity=DiagnosticSeverity.WARNING,
                            rule_id="FLUTTER-TEST-TIMEOUT",
                            message="Flutter test execution timed out after 30 seconds.",
                        )
                    )
                except Exception as e:
                    summary["flutter_test_status"] = "ERROR"
                    diagnostics.append(
                        QualityDiagnostic(
                            severity=DiagnosticSeverity.WARNING,
                            rule_id="FLUTTER-TEST-ERROR",
                            message=str(e),
                        )
                    )
            else:
                summary["flutter_test_status"] = "NOT_EVALUATED"
                diagnostics.append(
                    QualityDiagnostic(
                        severity=DiagnosticSeverity.INFO,
                        rule_id="FLUTTER-TEST-NOT-FOUND",
                        message="No flutter_test dependency detected; test step skipped.",
                    )
                )

            has_blocking = any(
                d.severity in (DiagnosticSeverity.CRITICAL, DiagnosticSeverity.ERROR) for d in diagnostics
            )
            overall_status = QualityStatus.FAIL if has_blocking else QualityStatus.PASS

            return QualityAuditResult(
                status=overall_status,
                language="dart",
                framework="flutter",
                diagnostics=diagnostics,
                checks_summary=summary,
            )
