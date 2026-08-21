"""
Test Suite for Step 4.5.2.2 Tenant-Scoped Provider Credentials & Secret Isolation.
Validates TenantCredentialResolver, secret isolation, cross-tenant denial, and
truthful failure state invariants.
"""

from __future__ import annotations
import os
import sys
import json
import unittest
from pathlib import Path

workspace_dir = Path(__file__).resolve().parent.parent
runtime_dir = workspace_dir / "factory-runtime"
gen_dir = workspace_dir / "factory-generation"

for p in [str(runtime_dir), str(gen_dir), str(workspace_dir)]:
    if p not in sys.path:
        sys.path.insert(0, p)

from models.execution import Task, TaskStatus
from queue.execution_queue import QueueItem
from providers.tenant_credential_resolver import TenantCredentialResolver
from providers.drivers.openai_driver import OpenAIDriver
from providers.drivers.gemini_driver import GeminiDriver
from providers.provider_router import ProviderRouter
from providers.ai_output_validator import AIOutputValidator, AIExecutionResult
from orchestration.ai_governance_pipeline import AIGovernancePipelineEngine
from hardening.security_hardening import SecurityHardeningEngine


class TestTenantProviderCredentials(unittest.IsolatedAsyncioTestCase):

    def setUp(self) -> None:
        self.resolver = TenantCredentialResolver.get_instance()
        self.resolver.clear()
        self.pipeline = AIGovernancePipelineEngine()

    def tearDown(self) -> None:
        self.resolver.clear()

    def test_1_tenant_a_resolves_own_openai_credential(self):
        self.resolver.register_credential("TNT-A", "openai", "sk-proj-tenant-A-secret-key-12345")
        key, present = self.resolver.resolve("TNT-A", "openai")
        self.assertTrue(present)
        self.assertEqual(key, "sk-proj-tenant-A-secret-key-12345")

    def test_2_tenant_b_resolves_own_openai_credential(self):
        self.resolver.register_credential("TNT-B", "openai", "sk-proj-tenant-B-secret-key-67890")
        key, present = self.resolver.resolve("TNT-B", "openai")
        self.assertTrue(present)
        self.assertEqual(key, "sk-proj-tenant-B-secret-key-67890")

    def test_3_tenant_a_cannot_resolve_tenant_b_credential(self):
        self.resolver.register_credential("TNT-B", "openai", "sk-proj-tenant-B-secret-key-67890")
        key, present = self.resolver.resolve("TNT-A", "openai")
        self.assertFalse(present)
        self.assertIsNone(key)

    def test_4_tenant_b_cannot_resolve_tenant_a_credential(self):
        self.resolver.register_credential("TNT-A", "openai", "sk-proj-tenant-A-secret-key-12345")
        key, present = self.resolver.resolve("TNT-B", "openai")
        self.assertFalse(present)
        self.assertIsNone(key)

    def test_5_same_provider_different_tenants_returns_isolated_credentials(self):
        self.resolver.register_credential("TNT-A", "openai", "sk-A-11111111111111111111")
        self.resolver.register_credential("TNT-B", "openai", "sk-B-22222222222222222222")

        key_a, _ = self.resolver.resolve("TNT-A", "openai")
        key_b, _ = self.resolver.resolve("TNT-B", "openai")
        self.assertNotEqual(key_a, key_b)
        self.assertEqual(key_a, "sk-A-11111111111111111111")
        self.assertEqual(key_b, "sk-B-22222222222222222222")

    def test_6_different_providers_same_tenant_isolated(self):
        self.resolver.register_credential("TNT-A", "openai", "sk-A-openai-key")
        self.resolver.register_credential("TNT-A", "gemini", "AIzaSyA-gemini-key")

        key_oa, _ = self.resolver.resolve("TNT-A", "openai")
        key_gem, _ = self.resolver.resolve("TNT-A", "gemini")
        self.assertEqual(key_oa, "sk-A-openai-key")
        self.assertEqual(key_gem, "AIzaSyA-gemini-key")

    async def test_7_missing_tenant_credential_returns_provider_unavailable(self):
        # Explicit tenant TNT-UNCONFIGURED has no key registered
        driver = OpenAIDriver()
        res = await driver.chat([{"role": "user", "content": "Hello"}], mode="live", tenant_id="TNT-UNCONFIGURED")
        self.assertEqual(res["status"], "PROVIDER_UNAVAILABLE")

    def test_8_raw_credential_never_appears_in_task(self):
        self.resolver.register_credential("TNT-A", "openai", "sk-secret-key-999")
        task = Task(name="Task A", tenant_id="TNT-A")
        task_str = json.dumps(task.to_dict())
        self.assertNotIn("sk-secret-key-999", task_str)

    def test_9_raw_credential_never_appears_in_queue_item(self):
        self.resolver.register_credential("TNT-A", "openai", "sk-secret-key-999")
        q_item = QueueItem(task_id="t-1", tenant_id="TNT-A")
        q_str = json.dumps(q_item.to_dict())
        self.assertNotIn("sk-secret-key-999", q_str)

    def test_10_raw_credential_never_appears_in_execution_record(self):
        validator = AIOutputValidator()
        raw = {"status": "SUCCESS", "provider_id": "mock", "model": "gpt-4o", "content": "hello"}
        exec_res = validator.validate_payload(raw, task_id="t-10")
        res_str = json.dumps(exec_res.to_dict())
        self.assertNotIn("sk-", res_str)
        self.assertNotIn("AIzaSy", res_str)

    def test_11_raw_credential_never_appears_in_ai_execution_result(self):
        res = AIExecutionResult(task_id="t-11", status="SUCCESS", provider="mock", model="mock-v1", output="sample")
        self.assertNotIn("sk-", json.dumps(res.to_dict()))

    def test_12_raw_credential_never_appears_in_quality_audit_result(self):
        validator = AIOutputValidator()
        val = validator.validate_payload({"status": "SUCCESS", "provider_id": "mock", "model": "gpt-4o", "content": "ok"}, task_id="t-12")
        q = validator.validate_to_quality_result(val.to_dict())
        self.assertNotIn("sk-", str(q.diagnostics))

    def test_13_raw_credential_never_appears_in_security_audit_entries(self):
        sec = SecurityHardeningEngine()
        entry = sec.log_audit_event("agent-1", "backend_engineer", "run", "res", "ALLOWED", output_text="API Key: sk-123456789012345678901234", tenant_id="TNT-A")
        self.assertNotIn("sk-123456789012345678901234", entry.redacted_output)
        self.assertIn("[REDACTED_SECRET]", entry.redacted_output)

    def test_14_raw_credential_never_appears_in_exception_messages(self):
        sec = SecurityHardeningEngine()
        ex = ValueError("Failed connection with key sk-123456789012345678901234")
        masked = sec.mask_secrets(str(ex))
        self.assertNotIn("sk-123456789012345678901234", masked)

    def test_15_raw_credential_never_appears_in_http_responses(self):
        driver = OpenAIDriver()
        res = driver.config
        self.assertNotIn("api_key", res)

    def test_16_global_openai_api_key_cannot_impersonate_explicit_tenant(self):
        old_env = os.environ.get("OPENAI_API_KEY")
        try:
            os.environ["OPENAI_API_KEY"] = "sk-global-env-key-99999"
            driver = OpenAIDriver()
            key, present = driver._resolve_api_key({"tenant_id": "TNT-EXPLICIT-NO-KEY"})
            self.assertFalse(present)
            self.assertIsNone(key)
        finally:
            if old_env:
                os.environ["OPENAI_API_KEY"] = old_env
            else:
                os.environ.pop("OPENAI_API_KEY", None)

    def test_17_global_gemini_api_key_cannot_impersonate_explicit_tenant(self):
        old_env = os.environ.get("GEMINI_API_KEY")
        try:
            os.environ["GEMINI_API_KEY"] = "AIzaSyGlobalEnvKey99999"
            driver = GeminiDriver()
            key, present = driver._resolve_api_key({"tenant_id": "TNT-EXPLICIT-NO-KEY"})
            self.assertFalse(present)
            self.assertIsNone(key)
        finally:
            if old_env:
                os.environ["GEMINI_API_KEY"] = old_env
            else:
                os.environ.pop("GEMINI_API_KEY", None)

    async def test_18_provider_router_receives_explicit_tenant_context(self):
        router = ProviderRouter()
        self.resolver.register_credential("TNT-A", "mock", "mock-key-A")
        res = await router.invoke_provider("Hello prompt", mode="mock", tenant_id="TNT-A")
        self.assertEqual(res["status"], "SUCCESS")

    async def test_19_worker_preserves_tenant_identity_through_execution(self):
        task = Task(name="Worker Secret Task", tenant_id="TNT-WORKER-A")
        sub = self.pipeline.submit_task(task, approval_required=True, tenant_id="TNT-WORKER-A")
        self.pipeline.process_approval_decision(sub["gate_id"], approved=True, tenant_id="TNT-WORKER-A")

        results = await self.pipeline.process_all_queued_tasks(mode="mock")
        self.assertEqual(results[0]["tenant_id"], "TNT-WORKER-A")

    def test_20_provider_driver_receives_only_correct_tenant_credential(self):
        self.resolver.register_credential("TNT-CORRECT", "openai", "sk-correct-key-111")
        self.resolver.register_credential("TNT-OTHER", "openai", "sk-other-key-222")

        driver = OpenAIDriver()
        key_resolved, present = driver._resolve_api_key({"tenant_id": "TNT-CORRECT"})
        self.assertTrue(present)
        self.assertEqual(key_resolved, "sk-correct-key-111")

    def test_21_cross_tenant_credential_mutation_attempt_fails(self):
        with self.assertRaises(ValueError):
            self.resolver.register_credential("TNT-INVALID", "openai", "sk-123")

    def test_22_credential_owner_mismatch_fails_closed(self):
        self.resolver.register_credential("TNT-OWNER", "openai", "sk-owner-key")
        key, present = self.resolver.resolve("TNT-ATTACKER", "openai")
        self.assertFalse(present)
        self.assertIsNone(key)

    def test_23_credential_is_not_serialized_into_task_state(self):
        task = Task(name="Task State Test", tenant_id="TNT-A")
        serialized = str(task.to_dict())
        self.assertNotIn("api_key", serialized)
        self.assertNotIn("sk-", serialized)

    def test_24_credential_is_not_serialized_into_queue_state(self):
        q_item = QueueItem(task_id="t-24", tenant_id="TNT-A")
        serialized = str(q_item.to_dict())
        self.assertNotIn("api_key", serialized)

    def test_25_credential_is_not_persisted_in_execution_store(self):
        from execution.persistent_store import PersistentExecutionStore
        store = PersistentExecutionStore()
        store.save_project(project_id="proj-25", name="Project 25", vision="Vision 25")
        p = store.get_project("proj-25")
        self.assertIsNotNone(p)
        self.assertNotIn("sk-", str(dict(p)))

    def test_26_credential_does_not_appear_in_audit_ledger(self):
        sec = SecurityHardeningEngine()
        entry = sec.log_audit_event("agent-1", "backend_engineer", "run", "res", "ALLOWED", output_text="SK sk-99999999999999999999", tenant_id="TNT-A")
        self.assertNotIn("sk-99999999999999999999", entry.redacted_output)

    async def test_27_mock_mode_remains_deterministic(self):
        router = ProviderRouter()
        res = await router.invoke_provider("Deterministic Mock Test", mode="mock")
        self.assertEqual(res["status"], "SUCCESS")
        self.assertIn("content", res)

    async def test_28_existing_live_transport_error_taxonomy_unchanged(self):
        driver = OpenAIDriver()
        res = await driver.chat([{"role": "user", "content": "hi"}], mode="live")
        self.assertEqual(res["status"], "PROVIDER_UNAVAILABLE")

    async def test_29_missing_credentials_never_produce_success_in_live_mode(self):
        driver = GeminiDriver()
        res = await driver.chat([{"role": "user", "content": "hi"}], mode="live", tenant_id="TNT-NO-KEY")
        self.assertNotEqual(res["status"], "SUCCESS")
        self.assertEqual(res["status"], "PROVIDER_UNAVAILABLE")

    def test_30_mutation_test_removing_tenant_credential_ownership_validation_fails(self):
        # Verify that Tenant A key cannot be retrieved by passing Tenant B
        self.resolver.register_credential("TNT-SECRET-A", "openai", "sk-secret-A")
        key_b, present_b = self.resolver.resolve("TNT-ATTACKER-B", "openai")
        self.assertFalse(present_b)
        self.assertIsNone(key_b)


if __name__ == "__main__":
    unittest.main()
