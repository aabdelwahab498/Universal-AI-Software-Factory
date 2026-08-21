"""
Unit & Integration Tests for C# / ASP.NET Core Stack Quality Adapter (v0.19.1)
Verifies C# stack detection, structural validation, dangerous code detection,
real dotnet build verification, timeout handling, toolchain gap fallback,
and non-mutation of input manifest.
"""

from __future__ import annotations
import os
import sys
import shutil
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock

workspace_dir = Path(__file__).resolve().parent.parent
gen_dir = workspace_dir / "factory-generation"
runtime_dir = workspace_dir / "factory-runtime"

for p in [str(gen_dir), str(workspace_dir), str(runtime_dir)]:
    if p not in sys.path:
        sys.path.insert(0, p)

from generation_core.generation_context import GenerationContext
from generation_quality.quality_contract import (
    QualityAuditResult,
    QualityStatus,
    QualityDiagnostic,
    DiagnosticSeverity,
)
from generation_quality.quality_registry import QualityAdapterRegistry
from generation_quality.csharp_adapter import CSharpQualityAdapter
from generation_quality.quality_validator import QualityPipelineValidator


class TestCSharpQualityAdapter(unittest.TestCase):

    def setUp(self):
        self.adapter = CSharpQualityAdapter()
        self.registry = QualityAdapterRegistry()
        self.registry.register(self.adapter)

        # Minimal buildable C# ASP.NET Core project manifest
        self.valid_csproj = """<Project Sdk="Microsoft.NET.Sdk.Web">
  <PropertyGroup>
    <TargetFramework>net8.0</TargetFramework>
    <Nullable>enable</Nullable>
    <ImplicitUsings>enable</ImplicitUsings>
  </PropertyGroup>
</Project>"""

        self.valid_program_cs = """var builder = WebApplication.CreateBuilder(args);
var app = builder.Build();
app.MapGet("/", () => "Hello World!");
app.Run();"""

        self.valid_manifest = {
            "README.md": "# C# App Docs",
            "TestApp.csproj": self.valid_csproj,
            "Program.cs": self.valid_program_cs,
            "tests/TestAppTests.cs": "// Unit test placeholder"
        }

    def test_stack_detection_csharp_context(self):
        """1. C# context resolves to CSharpQualityAdapter."""
        ctx_cs = GenerationContext(language="csharp", backend_framework="aspnetcore")
        self.assertTrue(self.adapter.supports(ctx_cs))

        resolved = self.registry.resolve(ctx_cs)
        self.assertIsNotNone(resolved)
        self.assertEqual(resolved.adapter_name, "csharp_aspnetcore_adapter")

    def test_stack_detection_non_csharp_context(self):
        """2. Non-C# context (e.g. Python, NestJS, Flutter) does NOT resolve to CSharpQualityAdapter."""
        ctx_py = GenerationContext(language="python", backend_framework="fastapi")
        self.assertFalse(self.adapter.supports(ctx_py))

        ctx_ts = GenerationContext(language="typescript", backend_framework="nestjs")
        self.assertFalse(self.adapter.supports(ctx_ts))

        ctx_dart = GenerationContext(language="dart", frontend_framework="flutter")
        self.assertFalse(self.adapter.supports(ctx_dart))

        # Resolution returns None if only C# adapter is registered
        self.assertIsNone(self.registry.resolve(ctx_py))

    def test_valid_manifest_structural_pass(self):
        """3. Valid generated C# manifest passes structural validation."""
        ctx = GenerationContext(language="csharp", backend_framework="aspnetcore")
        res = self.adapter.validate(self.valid_manifest, ctx)
        self.assertTrue(isinstance(res, QualityAuditResult))
        self.assertTrue(res.accepted)
        # Should not have any ERROR or CRITICAL diagnostics
        blocking = [d for d in res.diagnostics if d.severity in (DiagnosticSeverity.CRITICAL, DiagnosticSeverity.ERROR)]
        self.assertEqual(len(blocking), 0)

    def test_missing_csproj_detected(self):
        """4. Missing .csproj is detected when required."""
        ctx = GenerationContext(language="csharp", backend_framework="aspnetcore")
        manifest_no_csproj = {
            "Program.cs": self.valid_program_cs
        }
        res = self.adapter.validate(manifest_no_csproj, ctx)
        self.assertFalse(res.accepted)
        self.assertEqual(res.status, QualityStatus.FAIL)
        rule_ids = [d.rule_id for d in res.diagnostics]
        self.assertIn("CS-MISSING-CSPROJ", rule_ids)

    def test_missing_program_cs_warning(self):
        """5. Missing Program.cs is detected when C# files exist."""
        ctx = GenerationContext(language="csharp", backend_framework="aspnetcore")
        manifest_no_program = {
            "TestApp.csproj": self.valid_csproj,
            "Services/AppService.cs": "public class AppService {}"
        }
        res = self.adapter.validate(manifest_no_program, ctx)
        rule_ids = [d.rule_id for d in res.diagnostics]
        self.assertIn("CS-MISSING-PROGRAM", rule_ids)

    def test_dangerous_process_start_detected(self):
        """Negative test: Dangerous Process.Start invocation is flagged as ERROR."""
        ctx = GenerationContext(language="csharp", backend_framework="aspnetcore")
        dangerous_manifest = {
            "TestApp.csproj": self.valid_csproj,
            "Program.cs": self.valid_program_cs,
            "Controllers/BadController.cs": """using System.Diagnostics;
public class BadController {
    public void Exec() {
        Process.Start("cmd.exe", "/c calc");
    }
}"""
        }
        res = self.adapter.validate(dangerous_manifest, ctx)
        self.assertFalse(res.accepted)
        self.assertEqual(res.status, QualityStatus.FAIL)
        rule_ids = [d.rule_id for d in res.diagnostics]
        self.assertIn("CS-DANGEROUS-PROCESS-START", rule_ids)

    def test_real_dotnet_build_success_when_available(self):
        """7. Valid C# project performs actual dotnet build if dotnet exists on system PATH."""
        if not shutil.which("dotnet"):
            self.skipTest("dotnet CLI is not installed on system PATH")

        ctx = GenerationContext(language="csharp", backend_framework="aspnetcore")
        res = self.adapter.validate(self.valid_manifest, ctx)
        self.assertTrue(res.accepted)
        self.assertEqual(res.status, QualityStatus.PASS)
        rule_ids = [d.rule_id for d in res.diagnostics]
        self.assertIn("CS-BUILD-SUCCESS", rule_ids)
        self.assertTrue(res.checks_summary.get("build_evaluated"))

    def test_deliberately_broken_csharp_build_failed(self):
        """6 & 8. Deliberately broken C# project produces a real build failure (CS-BUILD-FAILED)."""
        if not shutil.which("dotnet"):
            self.skipTest("dotnet CLI is not installed on system PATH")

        ctx = GenerationContext(language="csharp", backend_framework="aspnetcore")
        broken_manifest = {
            "TestApp.csproj": self.valid_csproj,
            "Program.cs": "THIS IS INVALID CSHARP CODE SYNTAX ERROR $$$$$$;"
        }
        res = self.adapter.validate(broken_manifest, ctx)
        self.assertFalse(res.accepted)
        self.assertEqual(res.status, QualityStatus.FAIL)
        rule_ids = [d.rule_id for d in res.diagnostics]
        self.assertIn("CS-BUILD-FAILED", rule_ids)

        failed_diag = next(d for d in res.diagnostics if d.rule_id == "CS-BUILD-FAILED")
        self.assertEqual(failed_diag.severity, DiagnosticSeverity.ERROR)
        self.assertIsNotNone(failed_diag.metadata)
        self.assertIn("exit_code", failed_diag.metadata)
        self.assertNotEqual(failed_diag.metadata["exit_code"], 0)

    @patch("subprocess.run")
    def test_build_timeout_produces_cs_build_timeout(self, mock_run):
        """9. Build timeout produces CS-BUILD-TIMEOUT."""
        import subprocess
        mock_run.side_effect = subprocess.TimeoutExpired(cmd="dotnet build", timeout=5)

        adapter = CSharpQualityAdapter(build_timeout_seconds=5)
        ctx = GenerationContext(language="csharp", backend_framework="aspnetcore")

        with patch("shutil.which", return_value="C:\\Program Files\\dotnet\\dotnet.exe"):
            res = adapter.validate(self.valid_manifest, ctx)

        self.assertFalse(res.accepted)
        self.assertEqual(res.status, QualityStatus.FAIL)
        rule_ids = [d.rule_id for d in res.diagnostics]
        self.assertIn("CS-BUILD-TIMEOUT", rule_ids)

    @patch("shutil.which", return_value=None)
    def test_dotnet_unavailable_produces_not_evaluated(self, mock_which):
        """10. dotnet unavailable produces NOT_EVALUATED rather than PASS."""
        ctx = GenerationContext(language="csharp", backend_framework="aspnetcore")
        res = self.adapter.validate(self.valid_manifest, ctx)

        # Status must be NOT_EVALUATED when build cannot be run
        self.assertEqual(res.status, QualityStatus.NOT_EVALUATED)
        rule_ids = [d.rule_id for d in res.diagnostics]
        self.assertIn("CS-COMPILER-UNAVAILABLE", rule_ids)
        self.assertNotIn("CS-BUILD-SUCCESS", rule_ids)

    def test_adapter_does_not_mutate_input_manifest(self):
        """11. Adapter does not mutate the input manifest dictionary."""
        manifest_copy = dict(self.valid_manifest)
        ctx = GenerationContext(language="csharp", backend_framework="aspnetcore")
        self.adapter.validate(self.valid_manifest, ctx)
        self.assertEqual(self.valid_manifest, manifest_copy)

    def test_adapter_diagnostics_serialize_through_quality_audit_result(self):
        """12. Adapter diagnostics serialize cleanly to dict through QualityAuditResult."""
        ctx = GenerationContext(language="csharp", backend_framework="aspnetcore")
        res = self.adapter.validate(self.valid_manifest, ctx)
        res_dict = res.to_dict()

        self.assertIn("accepted", res_dict)
        self.assertIn("status", res_dict)
        self.assertIn("diagnostics", res_dict)
        self.assertIn("checks_summary", res_dict)
        self.assertIsInstance(res_dict["diagnostics"], list)

    def test_pipeline_integration_csharp(self):
        """Pipeline Integration: Full QualityPipelineValidator execution for C# stack."""
        pipeline = QualityPipelineValidator()
        ctx_cs = GenerationContext(language="csharp", backend_framework="aspnetcore")
        audit_res = pipeline.audit_and_accept_generated_artifacts(self.valid_manifest, ctx_cs)

        self.assertTrue(audit_res["accepted"])
        self.assertIn(audit_res["status"], ["PASS", "NOT_EVALUATED"])
        self.assertTrue(audit_res["checks_summary"]["adapter_pass"])


if __name__ == "__main__":
    unittest.main()
