"""
Test Suite for Step 4.5.2.3 Tenant Quotas, Rate Limiting & Resource Governance.
Validates TenantResourceGovernance, atomic concurrency reservation lifecycle,
rate limiting window resets, truthful rejection semantics, and cross-tenant
isolation boundaries.
"""

from __future__ import annotations
import os
import sys
import time
import json
import asyncio
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock

workspace_dir = Path(__file__).resolve().parent.parent
runtime_dir = workspace_dir / "factory-runtime"
gen_dir = workspace_dir / "factory-generation"

for p in [str(runtime_dir), str(gen_dir), str(workspace_dir)]:
    if p not in sys.path:
        sys.path.insert(0, p)

from models.execution import Task, TaskStatus
from queue.execution_queue import QueueItem
from providers.tenant_resource_governance import TenantResourceGovernance
from orchestration.ai_governance_pipeline import AIGovernancePipelineEngine
from hardening.security_hardening import SecurityHardeningEngine


class TestTenantResourceGovernance(unittest.IsolatedAsyncioTestCase):

    def setUp(self) -> None:
        self.gov = TenantResourceGovernance.get_instance()
        self.gov.clear()
        self.pipeline = AIGovernancePipelineEngine()

    def tearDown(self) -> None:
        self.gov.clear()

    def test_1_tenant_request_rate_limit_enforced(self):
        self.gov.register_tenant_quota("TNT-RATE", requests_per_window=3, window_seconds=60)
        self.assertTrue(self.gov.consume_request("TNT-RATE")[0])
        self.assertTrue(self.gov.consume_request("TNT-RATE")[0])
        self.assertTrue(self.gov.consume_request("TNT-RATE")[0])

        ok, code = self.gov.consume_request("TNT-RATE")
        self.assertFalse(ok)
        self.assertEqual(code, "RATE_LIMITED")

    def test_2_tenant_a_rate_usage_does_not_affect_tenant_b(self):
        self.gov.register_tenant_quota("TNT-A", requests_per_window=1, window_seconds=60)
        self.gov.register_tenant_quota("TNT-B", requests_per_window=5, window_seconds=60)

        self.assertTrue(self.gov.consume_request("TNT-A")[0])
        self.assertFalse(self.gov.consume_request("TNT-A")[0])

        # Tenant B should remain 100% unaffected
        self.assertTrue(self.gov.consume_request("TNT-B")[0])

    def test_3_execution_quota_enforced(self):
        self.gov.register_tenant_quota("TNT-EXEC", executions_per_window=2, window_seconds=60)
        self.assertTrue(self.gov.reserve_execution("TNT-EXEC")[0])
        self.assertTrue(self.gov.reserve_execution("TNT-EXEC")[0])

        ok, code = self.gov.reserve_execution("TNT-EXEC")
        self.assertFalse(ok)
        self.assertEqual(code, "QUOTA_EXCEEDED")

    def test_4_concurrent_execution_limit_enforced(self):
        self.gov.register_tenant_quota("TNT-CONC", max_concurrent_executions=2)
        self.assertTrue(self.gov.reserve_execution("TNT-CONC")[0])
        self.assertTrue(self.gov.reserve_execution("TNT-CONC")[0])

        ok, code = self.gov.reserve_execution("TNT-CONC")
        self.assertFalse(ok)
        self.assertEqual(code, "CONCURRENCY_LIMIT_REACHED")

    async def test_5_successful_execution_releases_concurrency_reservation(self):
        self.gov.register_tenant_quota("TNT-SUCCESS", max_concurrent_executions=1)
        task = Task(name="Success Task", tenant_id="TNT-SUCCESS")

        sub = self.pipeline.submit_task(task, approval_required=True, tenant_id="TNT-SUCCESS")
        status_before = self.gov.get_tenant_status("TNT-SUCCESS")
        self.assertEqual(status_before["active_executions"], 1)

        self.pipeline.process_approval_decision(sub["gate_id"], approved=True, tenant_id="TNT-SUCCESS")
        await self.pipeline.process_all_queued_tasks(mode="mock")

        status_after = self.gov.get_tenant_status("TNT-SUCCESS")
        self.assertEqual(status_after["active_executions"], 0)

    async def test_6_failed_execution_releases_concurrency_reservation(self):
        self.gov.register_tenant_quota("TNT-FAIL", max_concurrent_executions=1)
        task = Task(name="Fail Task", tenant_id="TNT-FAIL")

        sub = self.pipeline.submit_task(task, approval_required=False, tenant_id="TNT-FAIL")
        self.assertEqual(self.gov.get_tenant_status("TNT-FAIL")["active_executions"], 1)

        with patch.object(self.pipeline.provider_router, "invoke_provider", side_effect=RuntimeError("Provider crash")):
            await self.pipeline.execute_next_task(mode="mock")

        self.assertEqual(self.gov.get_tenant_status("TNT-FAIL")["active_executions"], 0)

    async def test_7_provider_unavailable_releases_reservation(self):
        self.gov.register_tenant_quota("TNT-UNAVAIL", max_concurrent_executions=1)
        task = Task(name="Unavail Task", tenant_id="TNT-UNAVAIL")

        sub = self.pipeline.submit_task(task, approval_required=False, tenant_id="TNT-UNAVAIL")
        self.assertEqual(self.gov.get_tenant_status("TNT-UNAVAIL")["active_executions"], 1)

        mock_resp = {"status": "PROVIDER_UNAVAILABLE", "provider_id": "openai", "content": ""}
        with patch.object(self.pipeline.provider_router, "invoke_provider", return_value=mock_resp):
            await self.pipeline.execute_next_task(mode="mock")

        self.assertEqual(self.gov.get_tenant_status("TNT-UNAVAIL")["active_executions"], 0)

    def test_8_rejected_execution_never_enters_queue(self):
        self.gov.register_tenant_quota("TNT-REJ", executions_per_window=1)
        self.gov.reserve_execution("TNT-REJ")

        task = Task(name="Blocked Task", tenant_id="TNT-REJ")
        with self.assertRaises(ValueError) as cm:
            self.pipeline.submit_task(task, approval_required=False, tenant_id="TNT-REJ")

        self.assertIn("QUOTA_EXCEEDED", str(cm.exception))
        self.assertTrue(self.pipeline.queue.is_empty())

    async def test_9_quota_rejection_never_calls_provider_router(self):
        self.gov.register_tenant_quota("TNT-NO-PROV", executions_per_window=1)
        self.gov.reserve_execution("TNT-NO-PROV")

        with patch.object(self.pipeline.provider_router, "invoke_provider") as mock_router:
            task = Task(name="Blocked", tenant_id="TNT-NO-PROV")
            with self.assertRaises(ValueError):
                self.pipeline.submit_task(task, approval_required=False, tenant_id="TNT-NO-PROV")
            mock_router.assert_not_called()

    async def test_10_rate_limit_rejection_never_calls_provider_router(self):
        self.gov.register_tenant_quota("TNT-NO-RATE", requests_per_window=1)
        self.gov.consume_request("TNT-NO-RATE")

        with patch.object(self.pipeline.provider_router, "invoke_provider") as mock_router:
            task = Task(name="Rate Blocked", tenant_id="TNT-NO-RATE")
            with self.assertRaises(ValueError) as cm:
                self.pipeline.submit_task(task, approval_required=False, tenant_id="TNT-NO-RATE")
            self.assertIn("RATE_LIMITED", str(cm.exception))
            mock_router.assert_not_called()

    def test_11_concurrent_requests_cannot_oversubscribe_quota(self):
        self.gov.register_tenant_quota("TNT-RACE", max_concurrent_executions=5)

        results = []
        def worker():
            ok, _ = self.gov.reserve_execution("TNT-RACE")
            results.append(ok)

        import threading
        threads = [threading.Thread(target=worker) for _ in range(20)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        success_count = sum(1 for r in results if r is True)
        self.assertEqual(success_count, 5)

    def test_12_tenant_a_cannot_consume_tenant_b_quota(self):
        self.gov.register_tenant_quota("TNT-A", executions_per_window=2)
        self.gov.register_tenant_quota("TNT-B", executions_per_window=2)

        self.gov.reserve_execution("TNT-A")
        self.gov.reserve_execution("TNT-A")
        self.assertFalse(self.gov.reserve_execution("TNT-A")[0])

        # Tenant B should still have full quota available
        self.assertTrue(self.gov.reserve_execution("TNT-B")[0])

    def test_13_tenant_a_cannot_release_tenant_b_reservation(self):
        self.gov.register_tenant_quota("TNT-A", max_concurrent_executions=1)
        self.gov.register_tenant_quota("TNT-B", max_concurrent_executions=1)

        self.gov.reserve_execution("TNT-B")
        self.assertEqual(self.gov.get_tenant_status("TNT-B")["active_executions"], 1)

        # Attempting to release TNT-A should NOT affect TNT-B
        self.gov.release_execution("TNT-A")
        self.assertEqual(self.gov.get_tenant_status("TNT-B")["active_executions"], 1)

    async def test_14_tenant_id_survives_full_pipeline(self):
        task = Task(name="Pipeline Survival", tenant_id="TNT-SURVIVE")
        sub = self.pipeline.submit_task(task, approval_required=True, tenant_id="TNT-SURVIVE")
        self.assertEqual(sub["tenant_id"], "TNT-SURVIVE")

        self.pipeline.process_approval_decision(sub["gate_id"], approved=True, tenant_id="TNT-SURVIVE")
        results = await self.pipeline.process_all_queued_tasks(mode="mock")

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["tenant_id"], "TNT-SURVIVE")

    def test_15_audit_entries_contain_tenant_id(self):
        sec = SecurityHardeningEngine()
        entry = sec.log_audit_event("agent-1", "backend_engineer", "quota_checked", "resource", "ALLOWED", tenant_id="TNT-AUDIT")
        self.assertEqual(entry.tenant_id, "TNT-AUDIT")

    def test_16_audit_entries_contain_no_raw_secrets(self):
        sec = SecurityHardeningEngine()
        entry = sec.log_audit_event("agent-1", "backend_engineer", "quota_checked", "res", "ALLOWED", output_text="Token sk-123456789012345678901234", tenant_id="TNT-AUDIT")
        self.assertNotIn("sk-123456789012345678901234", entry.redacted_output)

    def test_17_window_reset_works(self):
        self.gov.register_tenant_quota("TNT-RESET", requests_per_window=1, window_seconds=0.1)
        self.assertTrue(self.gov.consume_request("TNT-RESET")[0])
        self.assertFalse(self.gov.consume_request("TNT-RESET")[0])

        time.sleep(0.15)
        # After window expires, new request passes
        self.assertTrue(self.gov.consume_request("TNT-RESET")[0])

    async def test_18_terminal_failure_paths_release_reservations(self):
        self.gov.register_tenant_quota("TNT-REJECT-RELEASE", max_concurrent_executions=1)
        task = Task(name="Reject Release", tenant_id="TNT-REJECT-RELEASE")

        sub = self.pipeline.submit_task(task, approval_required=True, tenant_id="TNT-REJECT-RELEASE")
        self.assertEqual(self.gov.get_tenant_status("TNT-REJECT-RELEASE")["active_executions"], 1)

        # Reject gate decision
        self.pipeline.process_approval_decision(sub["gate_id"], approved=False, tenant_id="TNT-REJECT-RELEASE")
        self.assertEqual(self.gov.get_tenant_status("TNT-REJECT-RELEASE")["active_executions"], 0)

    async def test_19_provider_usage_recorded_only_when_reliable(self):
        task = Task(name="Usage Record", tenant_id="TNT-USAGE")
        sub = self.pipeline.submit_task(task, approval_required=False, tenant_id="TNT-USAGE")
        await self.pipeline.process_all_queued_tasks(mode="mock")

        status = self.gov.get_tenant_status("TNT-USAGE")
        self.assertGreaterEqual(status["total_executions"], 1)

    def test_20_mutation_test_bypass_attempt_fails(self):
        self.gov.register_tenant_quota("TNT-MUTATE", requests_per_window=1)
        self.gov.consume_request("TNT-MUTATE")

        # Second request must fail
        ok, code = self.gov.consume_request("TNT-MUTATE")
        self.assertFalse(ok)
        self.assertEqual(code, "RATE_LIMITED")


if __name__ == "__main__":
    unittest.main()
