"""
Tests for Quality Contract & Adapter Architecture (v0.19.1 Step 1).
Validates QualityDiagnostic, QualityAuditResult, DiagnosticSeverity, QualityStatus,
BaseStackQualityAdapter, QualityAdapterRegistry, QualityPipelineValidator integration,
deterministic acceptance policy, duplicate adapter handling, unsupported stack behavior,
and backward compatibility with existing factory generation pipeline.
"""

import unittest
import sys
from pathlib import Path

workspace_dir = Path(__file__).resolve().parent.parent
gen_dir = workspace_dir / "factory-generation"
runtime_dir = workspace_dir / "factory-runtime"

for p in [str(gen_dir), str(workspace_dir), str(runtime_dir)]:
    if p not in sys.path:
        sys.path.insert(0, p)

try:
    from factory_generation.generation_quality.quality_contract import (
        DiagnosticSeverity,
        QualityStatus,
        QualityDiagnostic,
        QualityAuditResult,
    )
    from factory_generation.generation_quality.base_adapter import BaseStackQualityAdapter
    from factory_generation.generation_quality.quality_registry import QualityAdapterRegistry
    from factory_generation.generation_quality.quality_validator import QualityPipelineValidator
    from factory_generation.generation_core.generation_context import GenerationContext
except ImportError:
    from generation_quality.quality_contract import (
        DiagnosticSeverity,
        QualityStatus,
        QualityDiagnostic,
        QualityAuditResult,
    )
    from generation_quality.base_adapter import BaseStackQualityAdapter
    from generation_quality.quality_registry import QualityAdapterRegistry
    from generation_quality.quality_validator import QualityPipelineValidator
    from generation_core.generation_context import GenerationContext


class DummyCSharpAdapter(BaseStackQualityAdapter):
    @property
    def adapter_name(self) -> str:
        return "csharp_dummy_adapter"

    @property
    def supported_languages(self) -> list[str]:
        return ["csharp"]

    @property
    def supported_frameworks(self) -> list[str]:
        return ["aspnet"]

    def validate(self, manifest: dict[str, str], context: GenerationContext) -> QualityAuditResult:
        has_cs = any(p.endswith(".cs") for p in manifest.keys())
        if not has_cs:
            return QualityAuditResult(
                status=QualityStatus.FAIL,
                language="csharp",
                framework="aspnet",
                diagnostics=[
                    QualityDiagnostic(
                        severity=DiagnosticSeverity.ERROR,
                        rule_id="CS-001",
                        message="No C# source files found in manifest.",
                        file="Program.cs"
                    )
                ]
            )
        return QualityAuditResult(
            status=QualityStatus.PASS,
            language="csharp",
            framework="aspnet",
            diagnostics=[
                QualityDiagnostic(
                    severity=DiagnosticSeverity.INFO,
                    rule_id="CS-000",
                    message="C# dummy validation passed."
                )
            ]
        )


class TestGenerationQualityArchitecture(unittest.TestCase):

    def setUp(self):
        self.registry = QualityAdapterRegistry()
        self.validator = QualityPipelineValidator(registry=self.registry)

    # ------------------------------------------------------------------
    # 1. QualityDiagnostic Tests
    # ------------------------------------------------------------------
    def test_quality_diagnostic_serialization(self):
        diag = QualityDiagnostic(
            severity=DiagnosticSeverity.CRITICAL,
            rule_id="SEC-001",
            message="Hardcoded API Key detected",
            file="config.py",
            line=42,
            metadata={"rule_type": "sast"}
        )
        d_dict = diag.to_dict()
        self.assertEqual(d_dict["severity"], "CRITICAL")
        self.assertEqual(d_dict["rule_id"], "SEC-001")
        self.assertEqual(d_dict["file"], "config.py")
        self.assertEqual(d_dict["line"], 42)

        reconstructed = QualityDiagnostic.from_dict(d_dict)
        self.assertEqual(reconstructed.severity, DiagnosticSeverity.CRITICAL)
        self.assertEqual(reconstructed.rule_id, "SEC-001")

    # ------------------------------------------------------------------
    # 2. QualityAuditResult & Acceptance Policy Semantics
    # ------------------------------------------------------------------
    def test_acceptance_policy_semantics(self):
        # PASS status without blocking diagnostics -> ACCEPTED
        res_pass = QualityAuditResult(status=QualityStatus.PASS)
        self.assertTrue(res_pass.accepted)

        # WARNING status with WARNING diagnostic -> ACCEPTED
        res_warn = QualityAuditResult(
            status=QualityStatus.WARNING,
            diagnostics=[
                QualityDiagnostic(
                    severity=DiagnosticSeverity.WARNING,
                    rule_id="STYLE-001",
                    message="Missing docstring"
                )
            ]
        )
        self.assertTrue(res_warn.accepted)

        # PASS status with ERROR diagnostic -> REJECTED (Structural impossibility)
        res_err = QualityAuditResult(
            status=QualityStatus.PASS,
            diagnostics=[
                QualityDiagnostic(
                    severity=DiagnosticSeverity.ERROR,
                    rule_id="SYNTAX-001",
                    message="Syntax error"
                )
            ]
        )
        self.assertFalse(res_err.accepted)

        # FAIL status -> REJECTED
        res_fail = QualityAuditResult(status=QualityStatus.FAIL)
        self.assertFalse(res_fail.accepted)

        # UNSUPPORTED_STACK status -> REJECTED
        res_unsupported = QualityAuditResult(status=QualityStatus.UNSUPPORTED_STACK)
        self.assertFalse(res_unsupported.accepted)

    # ------------------------------------------------------------------
    # 3. QualityAdapterRegistry Tests
    # ------------------------------------------------------------------
    def test_registry_registration_and_resolution(self):
        adapter = DummyCSharpAdapter()
        self.registry.register(adapter)
        self.assertIn("csharp_dummy_adapter", self.registry.list_adapters())

        ctx_cs = GenerationContext(language="csharp", backend_framework="aspnet")
        resolved = self.registry.resolve(ctx_cs)
        self.assertIsNotNone(resolved)
        self.assertEqual(resolved.adapter_name, "csharp_dummy_adapter")

        ctx_py = GenerationContext(language="python", backend_framework="fastapi")
        resolved_py = self.registry.resolve(ctx_py)
        self.assertIsNone(resolved_py)

    def test_registry_duplicate_prevention(self):
        adapter1 = DummyCSharpAdapter()
        adapter2 = DummyCSharpAdapter()

        self.registry.register(adapter1)
        with self.assertRaises(ValueError):
            self.registry.register(adapter2, override=False)

        # Override allows registration
        self.registry.register(adapter2, override=True)
        self.assertEqual(len(self.registry.list_adapters()), 1)

    # ------------------------------------------------------------------
    # 4. Pipeline Integration & Execution
    # ------------------------------------------------------------------
    def test_pipeline_adapter_execution(self):
        adapter = DummyCSharpAdapter()
        self.registry.register(adapter)

        ctx_cs = GenerationContext(language="csharp", backend_framework="aspnet")

        # Valid C# manifest -> ACCEPTED
        valid_manifest = {"Program.cs": "var app = WebApplication.CreateBuilder(args).Build(); app.Run();"}
        audit_pass = self.validator.audit_and_accept_generated_artifacts(valid_manifest, ctx_cs)
        self.assertTrue(audit_pass["accepted"])
        self.assertEqual(audit_pass["status"], "PASS")

        # Invalid C# manifest -> REJECTED via blocking diagnostic
        invalid_manifest = {"main.py": "print('not csharp')"}
        audit_fail = self.validator.audit_and_accept_generated_artifacts(invalid_manifest, ctx_cs)
        self.assertFalse(audit_fail["accepted"])
        self.assertEqual(audit_fail["status"], "FAIL")

    def test_pipeline_unregistered_stack_behavior(self):
        # Context provided for unregistered stack -> NOT_EVALUATED status, no crash
        ctx_unknown = GenerationContext(language="rust", backend_framework="actix")
        manifest = {"src/main.rs": "fn main() {}"}

        audit_res = self.validator.audit_and_accept_generated_artifacts(manifest, ctx_unknown)
        self.assertEqual(audit_res["status"], "NOT_EVALUATED")
        self.assertTrue(any(d["rule_id"] == "STACK-NOT-EVALUATED-001" for d in audit_res["diagnostics"]))

    def test_pipeline_backward_compatibility(self):
        # Legacy call signature (no context)
        manifest = {"README.md": "# Docs", "main.py": "print('hello')"}
        audit_legacy = self.validator.audit_and_accept_generated_artifacts(manifest)

        self.assertIn("accepted", audit_legacy)
        self.assertIn("security_engine_pass", audit_legacy)
        self.assertIn("knowledge_engine_pass", audit_legacy)
        self.assertIn("review_engine_pass", audit_legacy)
        self.assertIn("evolution_engine_pass", audit_legacy)
        self.assertTrue(audit_legacy["accepted"])


if __name__ == "__main__":
    unittest.main()
