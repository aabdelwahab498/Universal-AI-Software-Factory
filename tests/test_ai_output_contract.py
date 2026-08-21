"""
Tests for AI Service Quality Validation & Output Contract Hardening (v0.19.1 Step 4.2).
Validates AIExecutionResult DTO, AIOutputValidator payload inspection,
empty output rejection, error classification, secret isolation, and QualityAuditResult integration.
"""

from __future__ import annotations
import sys
import unittest
from pathlib import Path

workspace_dir = Path(__file__).resolve().parent.parent
runtime_dir = workspace_dir / "factory-runtime"
gen_dir = workspace_dir / "factory-generation"

for p in [str(runtime_dir), str(gen_dir), str(workspace_dir)]:
    if p not in sys.path:
        sys.path.insert(0, p)

from providers.ai_output_validator import AIOutputValidator, AIExecutionResult
from generation_quality.quality_contract import QualityAuditResult, QualityStatus, DiagnosticSeverity


class TestAIOutputContract(unittest.TestCase):

    def setUp(self) -> None:
        self.validator = AIOutputValidator()

    def test_valid_success_response(self):
        raw = {
            "status": "SUCCESS",
            "provider_id": "openai",
            "model": "gpt-4o",
            "content": "Valid AI generated output text",
            "usage": {"total_tokens": 50},
            "metadata": {"mode": "live", "credential_present": True}
        }
        res = self.validator.validate_payload(raw, task_id="t-001")
        self.assertEqual(res.task_id, "t-001")
        self.assertEqual(res.status, "SUCCESS")
        self.assertEqual(res.provider, "openai")
        self.assertEqual(res.model, "gpt-4o")
        self.assertEqual(res.output, "Valid AI generated output text")
        self.assertIsNone(res.error)

        q_res = self.validator.validate_to_quality_result(raw, task_id="t-001")
        self.assertEqual(q_res.status, QualityStatus.PASS)
        self.assertTrue(q_res.accepted)

    def test_empty_success_output_rejected(self):
        raw = {
            "status": "SUCCESS",
            "provider_id": "openai",
            "model": "gpt-4o",
            "content": "   ",
            "metadata": {"mode": "live"}
        }
        res = self.validator.validate_payload(raw)
        self.assertEqual(res.status, "PROVIDER_ERROR")
        self.assertIn("empty output", res.error.lower())

        q_res = self.validator.validate_to_quality_result(raw)
        self.assertEqual(q_res.status, QualityStatus.FAIL)
        self.assertFalse(q_res.accepted)
        self.assertTrue(any(d.rule_id == "AI-OUTPUT-001" for d in q_res.diagnostics))

    def test_malformed_response_rejected(self):
        raw = {"status": "UNKNOWN_CUSTOM_STATUS", "content": "Some text"}
        res = self.validator.validate_payload(raw)
        self.assertEqual(res.status, "INVALID_REQUEST")

        q_res = self.validator.validate_to_quality_result(raw)
        self.assertEqual(q_res.status, QualityStatus.FAIL)
        self.assertFalse(q_res.accepted)

    def test_structured_provider_failure_handled(self):
        raw = {
            "status": "PROVIDER_UNAVAILABLE",
            "provider_id": "gemini",
            "error": "Gemini API key unavailable",
            "metadata": {"mode": "live", "credential_present": False}
        }
        res = self.validator.validate_payload(raw)
        self.assertEqual(res.status, "PROVIDER_UNAVAILABLE")

        q_res = self.validator.validate_to_quality_result(raw)
        self.assertFalse(q_res.accepted)
        self.assertTrue(any(d.rule_id == "AI-CONTRACT-001" for d in q_res.diagnostics))

    def test_authentication_failure(self):
        raw = {"status": "AUTHENTICATION_ERROR", "provider": "openai", "error": "HTTP 401: Unauthorized"}
        res = self.validator.validate_payload(raw)
        self.assertEqual(res.status, "AUTHENTICATION_ERROR")
        q_res = self.validator.validate_to_quality_result(raw)
        self.assertFalse(q_res.accepted)

    def test_rate_limit_failure(self):
        raw = {"status": "RATE_LIMITED", "provider": "openai", "error": "HTTP 429: Too Many Requests"}
        res = self.validator.validate_payload(raw)
        self.assertEqual(res.status, "RATE_LIMITED")
        q_res = self.validator.validate_to_quality_result(raw)
        self.assertFalse(q_res.accepted)

    def test_network_failure(self):
        raw = {"status": "NETWORK_ERROR", "provider": "gemini", "error": "Connection refused"}
        res = self.validator.validate_payload(raw)
        self.assertEqual(res.status, "NETWORK_ERROR")
        q_res = self.validator.validate_to_quality_result(raw)
        self.assertFalse(q_res.accepted)

    def test_provider_unavailable(self):
        raw = {"status": "PROVIDER_UNAVAILABLE", "provider": "openai", "error": "Missing key"}
        res = self.validator.validate_payload(raw)
        self.assertEqual(res.status, "PROVIDER_UNAVAILABLE")
        q_res = self.validator.validate_to_quality_result(raw)
        self.assertFalse(q_res.accepted)

    def test_metadata_preservation(self):
        raw = {
            "status": "SUCCESS",
            "content": "Valid output",
            "metadata": {"execution_time_ms": 142, "tokens": 25}
        }
        res = self.validator.validate_payload(raw)
        self.assertEqual(res.metadata["execution_time_ms"], 142)

    def test_provider_attribution(self):
        raw = {"status": "SUCCESS", "provider_id": "claude", "content": "Response text"}
        res = self.validator.validate_payload(raw)
        self.assertEqual(res.provider, "claude")

    def test_model_attribution(self):
        raw = {"status": "SUCCESS", "model": "claude-3-5-sonnet", "content": "Response text"}
        res = self.validator.validate_payload(raw)
        self.assertEqual(res.model, "claude-3-5-sonnet")

    def test_secret_leakage_prevention_openai_key(self):
        raw = {
            "status": "SUCCESS",
            "content": "Output contains secret sk-proj-123456789012345678901234 inside text",
            "metadata": {"api_key": "sk-proj-123456789012345678901234"}
        }
        res = self.validator.validate_payload(raw)
        self.assertEqual(res.status, "PROVIDER_ERROR")
        self.assertNotIn("sk-proj-123456789012345678901234", res.output)
        self.assertIn("[REDACTED_SECRET]", res.output)

        q_res = self.validator.validate_to_quality_result(raw)
        self.assertEqual(q_res.status, QualityStatus.FAIL)
        self.assertFalse(q_res.accepted)
        self.assertTrue(any(d.rule_id == "AI-SECURITY-001" and d.severity == DiagnosticSeverity.CRITICAL for d in q_res.diagnostics))

    def test_secret_leakage_prevention_gemini_key(self):
        raw = {
            "status": "SUCCESS",
            "content": "Output with AIzaSyAbc123Xyz45678901234567890123456 key",
            "metadata": {}
        }
        res = self.validator.validate_payload(raw)
        self.assertEqual(res.status, "PROVIDER_ERROR")
        self.assertNotIn("AIzaSyAbc123Xyz45678901234567890123456", res.output)

    def test_serialization_safety(self):
        raw = {
            "status": "SUCCESS",
            "content": "Valid output",
            "metadata": {"non_serializable": object()}
        }
        res = self.validator.validate_payload(raw)
        self.assertEqual(res.status, "SUCCESS")
        self.assertIn("sanitized", res.metadata)

    def test_quality_audit_result_integration(self):
        raw = {"status": "SUCCESS", "content": "Valid AI code output"}
        q_res = self.validator.validate_to_quality_result(raw)
        self.assertIsInstance(q_res, QualityAuditResult)
        self.assertTrue(q_res.accepted)

    def test_mutation_no_false_success_path(self):
        # Force invalid payload combinations and verify zero false success paths exist
        invalid_payloads = [
            {"status": "SUCCESS", "content": ""},
            {"status": "AUTHENTICATION_ERROR", "content": "text"},
            {"status": "SUCCESS", "content": "Contains sk-123456789012345678901234"},
            {"status": "INVALID_CUSTOM_STATUS", "content": "text"}
        ]
        for p in invalid_payloads:
            q_res = self.validator.validate_to_quality_result(p)
            self.assertFalse(q_res.accepted, f"Payload {p} illegally passed validation")


if __name__ == "__main__":
    unittest.main()
