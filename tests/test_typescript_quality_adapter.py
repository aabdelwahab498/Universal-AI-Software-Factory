"""
Tests for NestJS / TypeScript Stack Quality Adapter (v0.19.1)
Verifies stack resolution, structural validation, SAST security checks,
optional tsc build fallbacks, manifest immutability, cross-stack isolation, and quality pipeline integration.
"""

import copy
import unittest
from unittest.mock import patch, MagicMock
import subprocess

from generation_quality.typescript_adapter import NestJSQualityAdapter
from generation_quality.quality_contract import (
    QualityAuditResult,
    QualityStatus,
    DiagnosticSeverity,
)
from generation_quality.quality_validator import QualityPipelineValidator
from generation_quality.quality_registry import QualityAdapterRegistry
from generation_quality.csharp_adapter import CSharpQualityAdapter
from generation_quality.python_adapter import PythonQualityAdapter
from generation_core.generation_context import GenerationContext


class TestNestJSQualityAdapter(unittest.TestCase):

    def setUp(self) -> None:
        self.adapter = NestJSQualityAdapter()
        self.valid_main_ts = '''
import { NestFactory } from '@nestjs/core';
import { AppModule } from './app.module';

async function bootstrap() {
  const app = await NestFactory.create(AppModule);
  await app.listen(3000);
}
bootstrap();
'''
        self.valid_package_json = '''
{
  "name": "generated-nestjs-app",
  "version": "1.0.0",
  "dependencies": {
    "@nestjs/core": "^10.0.0",
    "@nestjs/common": "^10.0.0"
  }
}
'''
        self.valid_tsconfig = '''
{
  "compilerOptions": {
    "module": "commonjs",
    "target": "es2021",
    "noEmit": true
  }
}
'''
        self.valid_manifest = {
            "src/main.ts": self.valid_main_ts.strip(),
            "package.json": self.valid_package_json.strip(),
            "tsconfig.json": self.valid_tsconfig.strip(),
        }

    def test_stack_detection_nestjs_context(self) -> None:
        """Verifies NestJSQualityAdapter supports NestJS and TypeScript context definitions."""
        ctx_lang = GenerationContext(language="typescript", backend_framework="none")
        ctx_fw = GenerationContext(language="none", backend_framework="nestjs")
        ctx_meta = GenerationContext(language="none", backend_framework="none")
        ctx_meta.metadata["stack"] = "nestjs_typescript"

        self.assertTrue(self.adapter.supports(ctx_lang))
        self.assertTrue(self.adapter.supports(ctx_fw))
        self.assertTrue(self.adapter.supports(ctx_meta))

    def test_stack_detection_non_nestjs_context(self) -> None:
        """Verifies NestJSQualityAdapter rejects C#, Python, and Flutter contexts."""
        ctx_cs = GenerationContext(language="csharp", backend_framework="aspnetcore")
        ctx_py = GenerationContext(language="python", backend_framework="fastapi")
        ctx_dart = GenerationContext(language="dart", backend_framework="none", frontend_framework="flutter")

        self.assertFalse(self.adapter.supports(ctx_cs))
        self.assertFalse(self.adapter.supports(ctx_py))
        self.assertFalse(self.adapter.supports(ctx_dart))

    def test_valid_manifest_pass(self) -> None:
        """Verifies valid NestJS manifest passes structural validation."""
        ctx = GenerationContext(language="typescript", backend_framework="nestjs")
        res = self.adapter.validate(self.valid_manifest, ctx)

        self.assertIsInstance(res, QualityAuditResult)
        self.assertEqual(res.status, QualityStatus.PASS)
        self.assertTrue(res.accepted)
        self.assertEqual(res.checks_summary["typescript_files"], 1)

    def test_empty_manifest_detected(self) -> None:
        """Verifies empty manifest produces TS-EMPTY-MANIFEST CRITICAL diagnostic."""
        res = self.adapter.validate({}, None)

        self.assertEqual(res.status, QualityStatus.FAIL)
        self.assertFalse(res.accepted)
        diag_ids = [d.rule_id for d in res.diagnostics]
        self.assertIn("TS-EMPTY-MANIFEST", diag_ids)

    def test_missing_main_warning(self) -> None:
        """Verifies missing main.ts produces TS-MISSING-MAIN WARNING diagnostic."""
        manifest = {
            "src/user.service.ts": "export class UserService {}",
            "package.json": self.valid_package_json,
            "tsconfig.json": self.valid_tsconfig,
        }
        res = self.adapter.validate(manifest, None)

        diag_ids = [d.rule_id for d in res.diagnostics]
        self.assertIn("TS-MISSING-MAIN", diag_ids)
        # WARNING does not block acceptance
        self.assertEqual(res.status, QualityStatus.PASS)

    def test_missing_package_json_warning(self) -> None:
        """Verifies missing package.json produces TS-MISSING-PACKAGE-JSON WARNING."""
        manifest = {
            "src/main.ts": self.valid_main_ts,
            "tsconfig.json": self.valid_tsconfig,
        }
        res = self.adapter.validate(manifest, None)

        diag_ids = [d.rule_id for d in res.diagnostics]
        self.assertIn("TS-MISSING-PACKAGE-JSON", diag_ids)
        self.assertTrue(res.accepted)

    def test_missing_tsconfig_warning(self) -> None:
        """Verifies missing tsconfig.json produces TS-MISSING-TSCONFIG WARNING."""
        manifest = {
            "src/main.ts": self.valid_main_ts,
            "package.json": self.valid_package_json,
        }
        res = self.adapter.validate(manifest, None)

        diag_ids = [d.rule_id for d in res.diagnostics]
        self.assertIn("TS-MISSING-TSCONFIG", diag_ids)

    def test_missing_nest_bootstrap_warning(self) -> None:
        """Verifies missing NestFactory bootstrap produces TS-MISSING-NEST-BOOTSTRAP WARNING."""
        manifest = {
            "src/main.ts": "console.log('Plain Node TS')",
            "package.json": self.valid_package_json,
            "tsconfig.json": self.valid_tsconfig,
        }
        res = self.adapter.validate(manifest, None)

        diag_ids = [d.rule_id for d in res.diagnostics]
        self.assertIn("TS-MISSING-NEST-BOOTSTRAP", diag_ids)

    def test_dangerous_eval_detected(self) -> None:
        """Verifies eval() or Function() constructor produces TS-DANGEROUS-EVAL ERROR diagnostic."""
        manifest = copy.deepcopy(self.valid_manifest)
        manifest["src/eval.service.ts"] = "export function unsafe(code: string) { return eval(code); }"

        res = self.adapter.validate(manifest, None)

        self.assertEqual(res.status, QualityStatus.FAIL)
        self.assertFalse(res.accepted)
        diag_ids = [d.rule_id for d in res.diagnostics]
        self.assertIn("TS-DANGEROUS-EVAL", diag_ids)

    def test_dangerous_child_process_detected(self) -> None:
        """Verifies child_process.execSync produces TS-DANGEROUS-CHILD-PROCESS ERROR diagnostic."""
        manifest = copy.deepcopy(self.valid_manifest)
        manifest["src/cmd.service.ts"] = "import { execSync } from 'child_process'; execSync('ls');"

        res = self.adapter.validate(manifest, None)

        self.assertEqual(res.status, QualityStatus.FAIL)
        self.assertFalse(res.accepted)
        diag_ids = [d.rule_id for d in res.diagnostics]
        self.assertIn("TS-DANGEROUS-CHILD-PROCESS", diag_ids)

    def test_compiler_unavailable_produces_not_evaluated(self) -> None:
        """Verifies missing tsc CLI produces TS-COMPILER-UNAVAILABLE and tsc_status=NOT_EVALUATED."""
        with patch("shutil.which", return_value=None):
            res = self.adapter.validate(self.valid_manifest, None)

            self.assertEqual(res.checks_summary["tsc_status"], "NOT_EVALUATED")
            diag_ids = [d.rule_id for d in res.diagnostics]
            self.assertIn("TS-COMPILER-UNAVAILABLE", diag_ids)
            # Missing optional toolchain should NOT fail valid manifest
            self.assertEqual(res.status, QualityStatus.PASS)

    @patch("shutil.which", return_value="/usr/bin/tsc")
    @patch("subprocess.run")
    def test_tsc_execution_when_mocked(self, mock_sub_run: MagicMock, mock_which: MagicMock) -> None:
        """Verifies tsc compilation execution paths when mocked."""
        # 1. Success case
        mock_sub_run.return_value = MagicMock(returncode=0, stdout="Build succeeded", stderr="")
        res_pass = self.adapter.validate(self.valid_manifest, None)
        self.assertEqual(res_pass.checks_summary["tsc_status"], "PASS")
        self.assertIn("TS-BUILD-SUCCESS", [d.rule_id for d in res_pass.diagnostics])

        # 2. Failure case
        mock_sub_run.return_value = MagicMock(returncode=1, stdout="error TS2304: Cannot find name 'foo'", stderr="")
        res_fail = self.adapter.validate(self.valid_manifest, None)
        self.assertEqual(res_fail.checks_summary["tsc_status"], "FAIL")
        self.assertEqual(res_fail.status, QualityStatus.FAIL)
        self.assertIn("TS-BUILD-FAILED", [d.rule_id for d in res_fail.diagnostics])

        # 3. Timeout case
        mock_sub_run.side_effect = subprocess.TimeoutExpired(cmd="tsc", timeout=30)
        res_timeout = self.adapter.validate(self.valid_manifest, None)
        self.assertEqual(res_timeout.checks_summary["tsc_status"], "TIMEOUT")
        self.assertEqual(res_timeout.status, QualityStatus.FAIL)
        self.assertIn("TS-BUILD-TIMEOUT", [d.rule_id for d in res_timeout.diagnostics])

    def test_adapter_does_not_mutate_input_manifest(self) -> None:
        """Verifies adapter does not mutate the input manifest dictionary or its contents."""
        manifest_copy = copy.deepcopy(self.valid_manifest)
        self.adapter.validate(self.valid_manifest, None)
        self.assertEqual(self.valid_manifest, manifest_copy)

    def test_adapter_diagnostics_serialize_through_quality_audit_result(self) -> None:
        """Verifies diagnostic serialization to dictionary."""
        ctx = GenerationContext(language="typescript", backend_framework="nestjs")
        res = self.adapter.validate(self.valid_manifest, ctx)
        d_dict = res.to_dict()

        self.assertEqual(d_dict["language"], "typescript")
        self.assertEqual(d_dict["framework"], "nestjs")
        self.assertIn("diagnostics", d_dict)
        self.assertIn("checks_summary", d_dict)

    def test_registry_cross_stack_resolution(self) -> None:
        """Verifies QualityAdapterRegistry resolves C#, Python, and NestJS adapters deterministically."""
        registry = QualityAdapterRegistry()
        registry.register(CSharpQualityAdapter())
        registry.register(PythonQualityAdapter())
        registry.register(NestJSQualityAdapter())

        ctx_cs = GenerationContext(language="csharp", backend_framework="aspnetcore")
        ctx_py = GenerationContext(language="python", backend_framework="fastapi")
        ctx_ts = GenerationContext(language="typescript", backend_framework="nestjs")

        self.assertEqual(registry.resolve(ctx_cs).adapter_name, "csharp_aspnetcore_adapter")
        self.assertEqual(registry.resolve(ctx_py).adapter_name, "python_fastapi_adapter")
        self.assertEqual(registry.resolve(ctx_ts).adapter_name, "nestjs_typescript_adapter")

    def test_pipeline_integration_nestjs(self) -> None:
        """Verifies QualityPipelineValidator automatically registers and invokes NestJSQualityAdapter."""
        pipeline = QualityPipelineValidator()
        ctx = GenerationContext(language="typescript", backend_framework="nestjs")

        audit_dict = pipeline.audit_and_accept_generated_artifacts(self.valid_manifest, ctx)

        self.assertTrue(audit_dict["accepted"])
        self.assertIn("checks_summary", audit_dict)


if __name__ == "__main__":
    unittest.main()
