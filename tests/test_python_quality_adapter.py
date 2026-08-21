"""
Tests for Python / FastAPI Stack Quality Adapter (v0.19.1)
Verifies stack resolution, AST syntax validation, bytecode compilation, SAST security checks,
optional Ruff linter fallbacks, manifest immutability, and canonical quality pipeline integration.
"""

import copy
import unittest
from unittest.mock import patch, MagicMock
import subprocess

from generation_quality.python_adapter import PythonQualityAdapter
from generation_quality.quality_contract import (
    QualityAuditResult,
    QualityStatus,
    DiagnosticSeverity,
)
from generation_quality.quality_validator import QualityPipelineValidator
from generation_core.generation_context import GenerationContext


class TestPythonQualityAdapter(unittest.TestCase):

    def setUp(self) -> None:
        self.adapter = PythonQualityAdapter()
        self.valid_main_py = '''
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Test Python API", version="1.0.0")

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
'''
        self.valid_requirements = '''
fastapi>=0.104.0
uvicorn[standard]>=0.24.0
pydantic>=2.5.0
'''
        self.valid_config_py = '''
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str = "TestApp"

settings = Settings()
'''
        self.valid_manifest = {
            "app/main.py": self.valid_main_py.strip(),
            "requirements.txt": self.valid_requirements.strip(),
            "app/core/config.py": self.valid_config_py.strip(),
        }

    def test_stack_detection_python_context(self) -> None:
        """Verifies PythonQualityAdapter supports Python and FastAPI context definitions."""
        ctx_lang = GenerationContext(language="python", backend_framework="none")
        ctx_fw = GenerationContext(language="none", backend_framework="fastapi")
        ctx_meta = GenerationContext(language="none", backend_framework="none")
        ctx_meta.metadata["stack"] = "python_fastapi"

        self.assertTrue(self.adapter.supports(ctx_lang))
        self.assertTrue(self.adapter.supports(ctx_fw))
        self.assertTrue(self.adapter.supports(ctx_meta))

    def test_stack_detection_non_python_context(self) -> None:
        """Verifies PythonQualityAdapter rejects C#, NestJS, and Flutter contexts."""
        ctx_cs = GenerationContext(language="csharp", backend_framework="aspnetcore")
        ctx_ts = GenerationContext(language="typescript", backend_framework="nestjs")
        ctx_dart = GenerationContext(language="dart", backend_framework="none", frontend_framework="flutter")

        self.assertFalse(self.adapter.supports(ctx_cs))
        self.assertFalse(self.adapter.supports(ctx_ts))
        self.assertFalse(self.adapter.supports(ctx_dart))

    def test_valid_manifest_pass(self) -> None:
        """Verifies valid Python / FastAPI manifest passes quality audit with PASS status."""
        ctx = GenerationContext(language="python", backend_framework="fastapi")
        res = self.adapter.validate(self.valid_manifest, ctx)

        self.assertIsInstance(res, QualityAuditResult)
        self.assertEqual(res.status, QualityStatus.PASS)
        self.assertTrue(res.accepted)
        self.assertEqual(res.checks_summary["python_files"], 2)
        self.assertTrue(res.checks_summary["ast_syntax_pass"])
        self.assertTrue(res.checks_summary["compile_pass"])

    def test_empty_manifest_detected(self) -> None:
        """Verifies empty manifest produces PY-EMPTY-MANIFEST CRITICAL diagnostic."""
        res = self.adapter.validate({}, None)

        self.assertEqual(res.status, QualityStatus.FAIL)
        self.assertFalse(res.accepted)
        diag_ids = [d.rule_id for d in res.diagnostics]
        self.assertIn("PY-EMPTY-MANIFEST", diag_ids)

    def test_missing_main_warning(self) -> None:
        """Verifies missing main.py entry point produces PY-MISSING-MAIN WARNING diagnostic."""
        manifest = {
            "app/services/user_service.py": "def get_user(): return 'user'",
            "requirements.txt": "fastapi>=0.104.0",
        }
        res = self.adapter.validate(manifest, None)

        diag_ids = [d.rule_id for d in res.diagnostics]
        self.assertIn("PY-MISSING-MAIN", diag_ids)
        # WARNING does not block acceptance
        self.assertEqual(res.status, QualityStatus.PASS)
        self.assertTrue(res.accepted)

    def test_missing_dependencies_warning(self) -> None:
        """Verifies missing requirements.txt produces PY-MISSING-DEPENDENCIES WARNING."""
        manifest = {
            "app/main.py": self.valid_main_py,
        }
        res = self.adapter.validate(manifest, None)

        diag_ids = [d.rule_id for d in res.diagnostics]
        self.assertIn("PY-MISSING-DEPENDENCIES", diag_ids)
        self.assertTrue(res.accepted)

    def test_missing_fastapi_instance_warning(self) -> None:
        """Verifies python code without FastAPI/APIRouter produces PY-FASTAPI-MISSING-INSTANCE."""
        manifest = {
            "app/main.py": "print('hello world')",
            "requirements.txt": "fastapi>=0.104.0",
        }
        res = self.adapter.validate(manifest, None)

        diag_ids = [d.rule_id for d in res.diagnostics]
        self.assertIn("PY-FASTAPI-MISSING-INSTANCE", diag_ids)

    def test_dangerous_exec_eval_detected(self) -> None:
        """Verifies eval() or exec() calls produce PY-DANGEROUS-EXEC-EVAL ERROR diagnostic."""
        manifest = copy.deepcopy(self.valid_manifest)
        manifest["app/services/eval_service.py"] = "def unsafe(code): return eval(code)"

        res = self.adapter.validate(manifest, None)

        self.assertEqual(res.status, QualityStatus.FAIL)
        self.assertFalse(res.accepted)
        diag_ids = [d.rule_id for d in res.diagnostics]
        self.assertIn("PY-DANGEROUS-EXEC-EVAL", diag_ids)

    def test_dangerous_subprocess_shell_detected(self) -> None:
        """Verifies shell=True subprocess calls produce PY-DANGEROUS-SUBPROCESS-SHELL ERROR."""
        manifest = copy.deepcopy(self.valid_manifest)
        manifest["app/services/shell_service.py"] = "import subprocess\ndef run_cmd(cmd): subprocess.run(cmd, shell=True)"

        res = self.adapter.validate(manifest, None)

        self.assertEqual(res.status, QualityStatus.FAIL)
        self.assertFalse(res.accepted)
        diag_ids = [d.rule_id for d in res.diagnostics]
        self.assertIn("PY-DANGEROUS-SUBPROCESS-SHELL", diag_ids)

    def test_syntax_error_detected(self) -> None:
        """Verifies invalid Python syntax produces PY-SYNTAX-ERROR ERROR diagnostic."""
        manifest = copy.deepcopy(self.valid_manifest)
        manifest["app/main.py"] = "def broken_func(: INVALID SYNTAX $$$"

        res = self.adapter.validate(manifest, None)

        self.assertEqual(res.status, QualityStatus.FAIL)
        self.assertFalse(res.accepted)
        diag_ids = [d.rule_id for d in res.diagnostics]
        self.assertIn("PY-SYNTAX-ERROR", diag_ids)

    def test_ruff_unavailable_produces_not_evaluated(self) -> None:
        """Verifies missing ruff CLI produces PY-RUFF-UNAVAILABLE and ruff_status=NOT_EVALUATED."""
        with patch("shutil.which", return_value=None):
            res = self.adapter.validate(self.valid_manifest, None)

            self.assertEqual(res.checks_summary["ruff_status"], "NOT_EVALUATED")
            diag_ids = [d.rule_id for d in res.diagnostics]
            self.assertIn("PY-RUFF-UNAVAILABLE", diag_ids)
            # Missing optional toolchain should NOT fail valid manifest
            self.assertEqual(res.status, QualityStatus.PASS)

    @patch("shutil.which", return_value="/usr/bin/ruff")
    @patch("subprocess.run")
    def test_ruff_execution_when_mocked(self, mock_sub_run: MagicMock, mock_which: MagicMock) -> None:
        """Verifies ruff execution when ruff CLI is present."""
        # 1. Success case
        mock_sub_run.return_value = MagicMock(returncode=0, stdout="All checks passed!", stderr="")
        res_pass = self.adapter.validate(self.valid_manifest, None)
        self.assertEqual(res_pass.checks_summary["ruff_status"], "PASS")
        self.assertIn("PY-RUFF-SUCCESS", [d.rule_id for d in res_pass.diagnostics])

        # 2. Issues case
        mock_sub_run.return_value = MagicMock(returncode=1, stdout="F401 unused import", stderr="")
        res_warn = self.adapter.validate(self.valid_manifest, None)
        self.assertEqual(res_warn.checks_summary["ruff_status"], "WARNING")
        self.assertIn("PY-RUFF-FAILED", [d.rule_id for d in res_warn.diagnostics])

        # 3. Timeout case
        mock_sub_run.side_effect = subprocess.TimeoutExpired(cmd="ruff", timeout=30)
        res_timeout = self.adapter.validate(self.valid_manifest, None)
        self.assertEqual(res_timeout.checks_summary["ruff_status"], "TIMEOUT")
        self.assertIn("PY-RUFF-TIMEOUT", [d.rule_id for d in res_timeout.diagnostics])

    def test_adapter_does_not_mutate_input_manifest(self) -> None:
        """Verifies adapter does not mutate the input manifest dictionary or its contents."""
        manifest_copy = copy.deepcopy(self.valid_manifest)
        self.adapter.validate(self.valid_manifest, None)
        self.assertEqual(self.valid_manifest, manifest_copy)

    def test_adapter_diagnostics_serialize_through_quality_audit_result(self) -> None:
        """Verifies diagnostic serialization to dictionary."""
        ctx = GenerationContext(language="python", backend_framework="fastapi")
        res = self.adapter.validate(self.valid_manifest, ctx)
        d_dict = res.to_dict()

        self.assertEqual(d_dict["language"], "python")
        self.assertEqual(d_dict["framework"], "fastapi")
        self.assertIn("diagnostics", d_dict)
        self.assertIn("checks_summary", d_dict)

    def test_pipeline_integration_python(self) -> None:
        """Verifies QualityPipelineValidator automatically registers and invokes PythonQualityAdapter."""
        pipeline = QualityPipelineValidator()
        ctx = GenerationContext(language="python", backend_framework="fastapi")

        audit_dict = pipeline.audit_and_accept_generated_artifacts(self.valid_manifest, ctx)

        self.assertTrue(audit_dict["accepted"])
        self.assertIn("checks_summary", audit_dict)


if __name__ == "__main__":
    unittest.main()
