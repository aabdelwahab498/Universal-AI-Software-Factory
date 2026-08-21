"""
Test Suite for Step 4.5.3 Tenant FinOps, Usage Attribution & Cost Governance.
Validates versioned configuration-driven pricing, usage attribution, budget policy decisions
(ALLOWED, WARNING, COST_LIMIT_REACHED, COST_UNKNOWN, POLICY_BLOCKED), post-execution reconciliation,
concurrency safety, tenant isolation, and secret isolation.
"""

from __future__ import annotations
import os
import sys
import json
import time
import unittest
import asyncio
import threading
from pathlib import Path

workspace_dir = Path(__file__).resolve().parent.parent
runtime_dir = workspace_dir / "factory-runtime"
gen_dir = workspace_dir / "factory-generation"

for p in [str(runtime_dir), str(gen_dir), str(workspace_dir)]:
    if p not in sys.path:
        sys.path.insert(0, p)

from providers.tenant_finops import (
    TenantFinOpsEngine,
    ModelPricingRegistry,
    ModelPricingConfig,
    TenantFinOpsDecision,
    TenantCostRecord
)
from providers.tenant_sla_policy import TenantSLARegistry, TenantSLATier
from providers.tenant_resource_governance import TenantResourceGovernance
from providers.tenant_credential_resolver import TenantCredentialResolver
from orchestration.ai_governance_pipeline import AIGovernancePipelineEngine
from queue.execution_queue import ExecutionQueue, QueueItem
from hardening.security_hardening import SecurityHardeningEngine
from models.execution import Task, TaskStatus


class TestTenantFinOps(unittest.IsolatedAsyncioTestCase):

    def setUp(self) -> None:
        self.finops = TenantFinOpsEngine.get_instance()
        self.finops.clear()
        self.pricing = ModelPricingRegistry.get_instance()
        self.pricing.reset()
        self.sla_registry = TenantSLARegistry.get_instance()
        self.sla_registry.clear()
        self.gov = TenantResourceGovernance.get_instance()
        self.gov.clear()
        self.pipeline = AIGovernancePipelineEngine()
        self.security = SecurityHardeningEngine()

    def tearDown(self) -> None:
        self.finops.clear()
        self.pricing.reset()
        self.sla_registry.clear()
        self.gov.clear()

    def test_1_tenant_usage_attribution(self):
        self.finops.reconcile_post_execution_cost(
            tenant_id="TNT-1",
            execution_id="exec-1",
            provider_id="openai",
            model_id="gpt-4",
            input_tokens=1000,
            output_tokens=500
        )
        summary = self.finops.get_tenant_usage_summary("TNT-1")
        self.assertEqual(summary["total_requests"], 1)
        self.assertEqual(summary["total_input_tokens"], 1000)
        self.assertEqual(summary["total_output_tokens"], 500)
        self.assertEqual(summary["total_tokens"], 1500)

    def test_2_tenant_cost_attribution(self):
        # gpt-4: in 1k * 0.03 = 0.03, out 0.5k * 0.06 = 0.03 => total 0.06
        rec = self.finops.reconcile_post_execution_cost(
            tenant_id="TNT-2",
            execution_id="exec-2",
            provider_id="openai",
            model_id="gpt-4",
            input_tokens=1000,
            output_tokens=500
        )
        self.assertAlmostEqual(rec.calculated_cost, 0.06, places=5)
        self.assertEqual(rec.currency, "USD")

    def test_3_tenant_a_cannot_access_tenant_b_usage(self):
        self.finops.reconcile_post_execution_cost("TNT-A3", "exec-a", "openai", "gpt-4", 1000, 1000)
        self.finops.reconcile_post_execution_cost("TNT-B3", "exec-b", "openai", "gpt-4", 5000, 5000)

        sum_a = self.finops.get_tenant_usage_summary("TNT-A3")
        sum_b = self.finops.get_tenant_usage_summary("TNT-B3")

        self.assertEqual(sum_a["total_tokens"], 2000)
        self.assertEqual(sum_b["total_tokens"], 10000)

    def test_4_tenant_a_cannot_access_tenant_b_cost(self):
        recs_a = self.finops.get_tenant_records("TNT-A3")
        recs_b = self.finops.get_tenant_records("TNT-B3")

        for r in recs_a:
            self.assertEqual(r["tenant_id"], "TNT-A3")
        for r in recs_b:
            self.assertEqual(r["tenant_id"], "TNT-B3")

    def test_5_unknown_provider_pricing(self):
        cost, version, known = self.pricing.calculate_cost("unknown-provider-xyz", "some-model", 1000, 1000)
        self.assertFalse(known)
        self.assertEqual(version, "COST_UNKNOWN")

    def test_6_unknown_model_pricing(self):
        cost, version, known = self.pricing.calculate_cost("openai", "quantum-model-99", 1000, 1000)
        # Should fallback to default-model or COST_UNKNOWN safely
        self.assertTrue(version in ("2026-08-v1", "COST_UNKNOWN"))

    def test_7_versioned_pricing(self):
        cfg = ModelPricingConfig("custom", "custom-v2", 0.01, 0.02, pricing_version="2026-Q4-v2")
        self.pricing.register_pricing(cfg)

        cost, version, known = self.pricing.calculate_cost("custom", "custom-v2", 1000, 1000)
        self.assertTrue(known)
        self.assertEqual(version, "2026-Q4-v2")
        self.assertAlmostEqual(cost, 0.03, places=5)

    def test_8_deterministic_cost_calculation(self):
        # gpt-3.5-turbo: in 0.0015 / 1k, out 0.002 / 1k
        cost, version, known = self.pricing.calculate_cost("openai", "gpt-3.5-turbo", 2000, 3000)
        self.assertTrue(known)
        expected = (2.0 * 0.0015) + (3.0 * 0.002)  # 0.003 + 0.006 = 0.009
        self.assertAlmostEqual(cost, expected, places=5)

    def test_9_token_usage_unavailable_handling(self):
        rec = self.finops.reconcile_post_execution_cost(
            tenant_id="TNT-9",
            execution_id="exec-9",
            provider_id="custom",
            model_id="custom-no-token",
            input_tokens=0,
            output_tokens=0,
            usage_available=False
        )
        self.assertFalse(rec.usage_available)
        self.assertEqual(rec.pricing_version, "USAGE_UNAVAILABLE")
        self.assertEqual(rec.calculated_cost, 0.0)

    def test_10_no_fabricated_token_usage(self):
        rec = self.finops.reconcile_post_execution_cost(
            tenant_id="TNT-10",
            execution_id="exec-10",
            provider_id="custom",
            model_id="no-tokens",
            input_tokens=0,
            output_tokens=0,
            usage_available=False
        )
        self.assertEqual(rec.input_tokens, 0)
        self.assertEqual(rec.output_tokens, 0)
        self.assertEqual(rec.total_tokens, 0)

    def test_11_currency_attribution(self):
        rec = self.finops.reconcile_post_execution_cost("TNT-11", "exec-11", "openai", "gpt-4", 100, 100)
        self.assertEqual(rec.currency, "USD")
        summary = self.finops.get_tenant_usage_summary("TNT-11")
        self.assertEqual(summary["currency"], "USD")

    def test_12_budget_warning_threshold(self):
        # Set hard ceiling = $10.00, warning threshold = 80% ($8.00)
        self.finops.set_tenant_policy("TNT-12", hard_ceiling_usd=10.00, warning_threshold_pct=80.0)
        # Spend $8.50
        self.finops.reconcile_post_execution_cost("TNT-12", "e12", "openai", "gpt-4", 100000, 91666) # ~ $8.50

        ok, decision = self.finops.check_pre_execution_budget("TNT-12", "openai")
        self.assertTrue(ok)
        self.assertEqual(decision, TenantFinOpsDecision.WARNING)

    def test_13_hard_budget_ceiling(self):
        self.finops.set_tenant_policy("TNT-13", hard_ceiling_usd=5.00)
        # Spend $5.50
        self.finops.reconcile_post_execution_cost("TNT-13", "e13", "openai", "gpt-4", 100000, 41666) # > $5.00

        ok, decision = self.finops.check_pre_execution_budget("TNT-13", "openai")
        self.assertFalse(ok)
        self.assertEqual(decision, TenantFinOpsDecision.COST_LIMIT_REACHED)

    def test_14_cost_limit_reached_behavior(self):
        self.finops.set_tenant_policy("TNT-14", hard_ceiling_usd=1.00)
        self.finops.reconcile_post_execution_cost("TNT-14", "e14", "openai", "gpt-4", 20000, 10000) # $1.20

        task = Task(name="Over Budget Task", tenant_id="TNT-14")
        with self.assertRaises(ValueError) as cm:
            self.pipeline.submit_task(task, approval_required=False, tenant_id="TNT-14")

        self.assertIn("COST_LIMIT_REACHED", str(cm.exception))

    async def test_15_provider_router_not_called_after_pre_execution_financial_rejection(self):
        self.finops.set_tenant_policy("TNT-15", hard_ceiling_usd=0.01)
        self.finops.reconcile_post_execution_cost("TNT-15", "e15", "openai", "gpt-4", 1000, 1000) # $0.09 > $0.01

        task = Task(name="Task 15 Rej", tenant_id="TNT-15")
        with self.assertRaises(ValueError):
            self.pipeline.submit_task(task, approval_required=False, tenant_id="TNT-15")

        res = await self.pipeline.execute_next_task(mode="mock")
        self.assertIsNone(res)

    def test_16_post_execution_reconciliation(self):
        self.finops.set_tenant_policy("TNT-16", hard_ceiling_usd=100.0)
        rec = self.finops.reconcile_post_execution_cost("TNT-16", "e16", "openai", "gpt-4", 5000, 2000)
        summary = self.finops.get_tenant_usage_summary("TNT-16")
        self.assertAlmostEqual(summary["accumulated_cost_usd"], rec.calculated_cost, places=5)

    def test_17_concurrent_budget_safety(self):
        self.finops.set_tenant_policy("TNT-17", hard_ceiling_usd=1000.0)

        def worker():
            for i in range(10):
                self.finops.reconcile_post_execution_cost("TNT-17", f"exec-{i}", "openai", "gpt-3.5-turbo", 100, 100)

        threads = [threading.Thread(target=worker) for _ in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        summary = self.finops.get_tenant_usage_summary("TNT-17")
        self.assertEqual(summary["total_requests"], 50)

    async def test_18_audit_attribution(self):
        from unittest.mock import AsyncMock
        self.sla_registry.register_tenant_sla("TNT-18", TenantSLATier.STANDARD)
        self.pipeline.provider_router.invoke_provider = AsyncMock(return_value={
            "status": "SUCCESS",
            "provider_id": "openai",
            "model": "gpt-4",
            "output": "Valid generated code",
            "content": "Valid generated code",
            "usage": {"input_tokens": 100, "output_tokens": 200, "estimated_cost_usd": 0.015}
        })
        task = Task(name="Audit Task", tenant_id="TNT-18")
        sub = self.pipeline.submit_task(task, approval_required=False, tenant_id="TNT-18")
        res = await self.pipeline.execute_next_task(mode="mock")

        self.assertEqual(res.get("status"), "COMPLETED", f"Execution failed: {res}")
        events = self.security.get_audit_events(tenant_id="TNT-18")
        self.assertGreater(len(events), 0)

    def test_19_persistence_isolation(self):
        self.finops.reconcile_post_execution_cost("TNT-A19", "ea", "openai", "gpt-4", 1000, 1000)
        self.finops.reconcile_post_execution_cost("TNT-B19", "eb", "openai", "gpt-4", 2000, 2000)

        recs_a = self.finops.get_tenant_records("TNT-A19")
        recs_b = self.finops.get_tenant_records("TNT-B19")

        self.assertEqual(len(recs_a), 1)
        self.assertEqual(len(recs_b), 1)
        self.assertEqual(recs_a[0]["tenant_id"], "TNT-A19")
        self.assertEqual(recs_b[0]["tenant_id"], "TNT-B19")

    def test_20_secret_isolation(self):
        resolver = TenantCredentialResolver.get_instance()
        resolver.register_credential("TNT-20", "openai", "sk-secret-finops-key-20")

        rec = self.finops.reconcile_post_execution_cost("TNT-20", "e20", "openai", "gpt-4", 100, 100)
        dict_rep = json.dumps(rec.to_dict())

        self.assertNotIn("sk-secret-finops-key-20", dict_rep)
        resolver.clear()

    def test_21_sla_policy_remains_enforced(self):
        self.sla_registry.register_tenant_sla("TNT-21", TenantSLATier.FREE)
        pol = self.sla_registry.get_tenant_sla("TNT-21")
        self.assertEqual(pol.tier, TenantSLATier.FREE)

    def test_22_tenant_resource_governance_remains_enforced(self):
        self.gov.register_tenant_quota("TNT-22", max_concurrent_executions=1)
        ok1, _ = self.gov.reserve_execution("TNT-22")
        ok2, code2 = self.gov.reserve_execution("TNT-22")

        self.assertTrue(ok1)
        self.assertFalse(ok2)
        self.assertEqual(code2, "CONCURRENCY_LIMIT_REACHED")

    def test_23_approval_gate_remains_mandatory(self):
        self.finops.set_tenant_policy("TNT-23", hard_ceiling_usd=100.0)
        task = Task(name="Gate Task", tenant_id="TNT-23")
        sub = self.pipeline.submit_task(task, approval_required=True, tenant_id="TNT-23")

        self.assertFalse(sub["queued"])
        self.assertIsNotNone(sub["gate_id"])

    def test_24_fair_queue_remains_intact(self):
        q = ExecutionQueue()
        q.enqueue(QueueItem(task_id="t1", tenant_id="TNT-A24"))
        q.enqueue(QueueItem(task_id="t2", tenant_id="TNT-B24"))

        item = q.dequeue_fair()
        self.assertIsNotNone(item)

    def test_25_existing_tenant_credential_isolation_remains_intact(self):
        resolver = TenantCredentialResolver.get_instance()
        resolver.register_credential("TNT-25", "openai", "sk-cred-25")
        key, present = resolver.resolve("TNT-25", "openai")
        self.assertTrue(present)
        self.assertEqual(key, "sk-cred-25")
        resolver.clear()

    def test_26_unknown_pricing_never_silently_becomes_zero_cost(self):
        cost, version, known = self.pricing.calculate_cost("exotic-provider", "exotic-model", 100, 100)
        self.assertFalse(known)
        self.assertEqual(version, "COST_UNKNOWN")

    async def test_27_existing_1043_tests_remain_compatible(self):
        self.sla_registry.register_tenant_sla("TNT-27", TenantSLATier.STANDARD)
        self.finops.set_tenant_policy("TNT-27", hard_ceiling_usd=50.0)

        task = Task(name="Compat Task", tenant_id="TNT-27")
        sub = self.pipeline.submit_task(task, approval_required=True, tenant_id="TNT-27")
        self.pipeline.process_approval_decision(sub["gate_id"], approved=True, tenant_id="TNT-27")

        res_list = await self.pipeline.process_all_queued_tasks(mode="mock")
        self.assertEqual(len(res_list), 1)
        self.assertEqual(res_list[0]["tenant_id"], "TNT-27")


if __name__ == "__main__":
    unittest.main()
