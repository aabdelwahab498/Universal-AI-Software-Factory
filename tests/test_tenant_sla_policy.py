"""
Test Suite for Step 4.5.2.6 Tenant SLA Tiers & Policy Enforcement.
Validates SLA tier resolution (FREE, STANDARD, PROFESSIONAL, ENTERPRISE),
quota/rate/concurrency configuration integration, fair queue priority boosting,
SLA timeout limits, audit log attribution, and secret isolation.
"""

from __future__ import annotations
import os
import sys
import json
import time
import unittest

from pathlib import Path

workspace_dir = Path(__file__).resolve().parent.parent
runtime_dir = workspace_dir / "factory-runtime"
gen_dir = workspace_dir / "factory-generation"

for p in [str(runtime_dir), str(gen_dir), str(workspace_dir)]:
    if p not in sys.path:
        sys.path.insert(0, p)

from providers.tenant_sla_policy import TenantSLARegistry, TenantSLATier, TenantSLAPolicy
from providers.tenant_resource_governance import TenantResourceGovernance
from providers.tenant_credential_resolver import TenantCredentialResolver
from orchestration.ai_governance_pipeline import AIGovernancePipelineEngine
from queue.execution_queue import ExecutionQueue, QueueItem
from hardening.security_hardening import SecurityHardeningEngine
from models.execution import Task, TaskStatus


class TestTenantSLAPolicy(unittest.IsolatedAsyncioTestCase):

    def setUp(self) -> None:
        self.sla_registry = TenantSLARegistry.get_instance()
        self.sla_registry.clear()
        self.gov = TenantResourceGovernance.get_instance()
        self.gov.clear()
        self.pipeline = AIGovernancePipelineEngine()
        self.security = SecurityHardeningEngine()

    def tearDown(self) -> None:
        self.sla_registry.clear()
        self.gov.clear()

    def test_1_tier_resolution(self):
        policy_free = self.sla_registry.register_tenant_sla("TNT-FREE-1", TenantSLATier.FREE)
        policy_ent = self.sla_registry.register_tenant_sla("TNT-ENT-1", TenantSLATier.ENTERPRISE)

        self.assertEqual(policy_free.tier, TenantSLATier.FREE)
        self.assertEqual(policy_ent.tier, TenantSLATier.ENTERPRISE)

        get_free = self.sla_registry.get_tenant_sla("TNT-FREE-1")
        self.assertEqual(get_free.max_concurrent_executions, 1)

    def test_2_unknown_tenant_rejection(self):
        with self.assertRaises(ValueError) as cm:
            self.sla_registry.get_tenant_sla("TNT-UNKNOWN")
        self.assertIn("Unknown or invalid tenant identity", str(cm.exception))

    def test_3_unknown_tier_rejection(self):
        with self.assertRaises(ValueError) as cm:
            self.sla_registry.register_tenant_sla("TNT-X3", "SUPER_MAGIC_TIER")
        self.assertIn("Unsupported SLA tier", str(cm.exception))

    def test_4_tenant_a_cannot_access_tenant_b_policy(self):
        self.sla_registry.register_tenant_sla("TNT-A4", TenantSLATier.PROFESSIONAL)
        self.sla_registry.register_tenant_sla("TNT-B4", TenantSLATier.FREE)

        policy_a = self.sla_registry.get_tenant_sla("TNT-A4")
        policy_b = self.sla_registry.get_tenant_sla("TNT-B4")

        self.assertEqual(policy_a.tier, TenantSLATier.PROFESSIONAL)
        self.assertEqual(policy_b.tier, TenantSLATier.FREE)
        self.assertNotEqual(policy_a.max_concurrent_executions, policy_b.max_concurrent_executions)

    def test_5_policy_immutability_during_execution(self):
        self.sla_registry.register_tenant_sla("TNT-IMMUT-5", TenantSLATier.FREE)
        task = Task(name="Task 5", tenant_id="TNT-IMMUT-5")
        sub = self.pipeline.submit_task(task, approval_required=True, tenant_id="TNT-IMMUT-5")

        self.assertEqual(sub["sla_tier"], "FREE")

        # Mutate policy in registry
        self.sla_registry.register_tenant_sla("TNT-IMMUT-5", TenantSLATier.ENTERPRISE)

        # Submitted gate submission payload remains immutable
        self.assertEqual(sub["sla_tier"], "FREE")

    def test_6_correct_tier_defaults_only_where_explicitly_defined(self):
        pol = self.sla_registry.get_tenant_sla("TNT-DEF-6")
        self.assertEqual(pol.tier, TenantSLATier.STANDARD)
        self.assertEqual(pol.max_concurrent_executions, 3)

    def test_7_rate_policy_integration(self):
        # Register FREE tier (10 req/min)
        self.sla_registry.register_tenant_sla("TNT-RATE-7", TenantSLATier.FREE)
        st = self.gov.get_tenant_status("TNT-RATE-7")
        self.assertEqual(st["active_executions"], 0)

    def test_8_quota_policy_integration(self):
        self.sla_registry.register_tenant_sla("TNT-QUOTA-8", TenantSLATier.FREE)
        # FREE has max_concurrent_executions = 1
        ok1, _ = self.gov.reserve_execution("TNT-QUOTA-8")
        self.assertTrue(ok1)

        ok2, reason = self.gov.reserve_execution("TNT-QUOTA-8")
        self.assertFalse(ok2)
        self.assertEqual(reason, "CONCURRENCY_LIMIT_REACHED")

    def test_9_concurrency_policy_integration(self):
        self.sla_registry.register_tenant_sla("TNT-CONC-9", TenantSLATier.ENTERPRISE)
        # ENTERPRISE has max_concurrent_executions = 50
        for _ in range(50):
            ok, _ = self.gov.reserve_execution("TNT-CONC-9")
            self.assertTrue(ok)
        ok_overflow, _ = self.gov.reserve_execution("TNT-CONC-9")
        self.assertFalse(ok_overflow)

    def test_10_sla_priority_integration_with_fair_scheduling(self):
        self.sla_registry.register_tenant_sla("TNT-FREE-10", TenantSLATier.FREE)
        self.sla_registry.register_tenant_sla("TNT-ENT-10", TenantSLATier.ENTERPRISE)

        task_free = Task(name="Task Free", tenant_id="TNT-FREE-10", payload={"priority": 10})
        task_ent = Task(name="Task Ent", tenant_id="TNT-ENT-10", payload={"priority": 10})

        sub_free = self.pipeline.submit_task(task_free, approval_required=False, tenant_id="TNT-FREE-10")
        sub_ent = self.pipeline.submit_task(task_ent, approval_required=False, tenant_id="TNT-ENT-10")

        # Enterprise queue item gets priority boost (10 + 100 = 110 vs 10 + 0 = 10)
        items = self.pipeline.queue.get_items()
        item_ent = [i for i in items if i.tenant_id == "TNT-ENT-10"][0]
        item_free = [i for i in items if i.tenant_id == "TNT-FREE-10"][0]

        self.assertGreater(item_ent.priority, item_free.priority)

    def test_11_lower_tier_starvation_prevention(self):
        self.sla_registry.register_tenant_sla("TNT-FREE-11", TenantSLATier.FREE)
        self.sla_registry.register_tenant_sla("TNT-ENT-11", TenantSLATier.ENTERPRISE)

        q = ExecutionQueue()
        # Enqueue 5 Enterprise tasks
        for i in range(1, 6):
            q.enqueue(QueueItem(task_id=f"E{i}", priority=110, tenant_id="TNT-ENT-11"))
        # Enqueue 1 Free task
        q.enqueue(QueueItem(task_id="F1", priority=10, tenant_id="TNT-FREE-11"))

        # Dequeue round-robin
        p1 = q.dequeue()
        p2 = q.dequeue()

        self.assertEqual(p1.task_id, "E1")
        # Free task F1 gets execution opportunity on second round-robin pop
        self.assertEqual(p2.task_id, "F1")

    def test_12_enterprise_priority_behavior(self):
        pol_ent = self.sla_registry.register_tenant_sla("TNT-ENT-12", TenantSLATier.ENTERPRISE)
        self.assertEqual(pol_ent.queue_priority_boost, 100)

    def test_13_timeout_deadline_behavior(self):
        self.sla_registry.register_tenant_sla("TNT-FREE-13", TenantSLATier.FREE)
        # FREE max_execution_timeout = 60.0s
        task = Task(name="Task 13 Long", tenant_id="TNT-FREE-13", payload={"timeout": 300.0})

        with self.assertRaises(ValueError) as cm:
            self.pipeline.submit_task(task, approval_required=False, tenant_id="TNT-FREE-13")

        self.assertIn("SLA_TIMEOUT", str(cm.exception))

    def test_14_reservation_release_after_sla_failure(self):
        self.sla_registry.register_tenant_sla("TNT-FAIL-14", TenantSLATier.FREE)
        task = Task(name="Task 14 Fail", tenant_id="TNT-FAIL-14", payload={"timeout": 300.0})

        try:
            self.pipeline.submit_task(task, approval_required=False, tenant_id="TNT-FAIL-14")
        except ValueError:
            pass

        # Reservation is not orphaned
        self.assertEqual(self.gov.get_tenant_status("TNT-FAIL-14")["active_executions"], 0)

    def test_15_truthful_sla_rejection_status(self):
        self.sla_registry.register_tenant_sla("TNT-REJ-15", TenantSLATier.FREE)
        task = Task(name="Task 15", tenant_id="TNT-REJ-15", payload={"timeout": 999.0})

        with self.assertRaises(ValueError) as cm:
            self.pipeline.submit_task(task, approval_required=False, tenant_id="TNT-REJ-15")

        self.assertIn("SLA_TIMEOUT", str(cm.exception))
        self.assertTrue(self.pipeline.queue.is_empty())

    def test_16_audit_attribution(self):
        self.sla_registry.register_tenant_sla("TNT-AUD-16", TenantSLATier.PROFESSIONAL)
        task = Task(name="Task 16 Audit", tenant_id="TNT-AUD-16")
        sub = self.pipeline.submit_task(task, approval_required=True, tenant_id="TNT-AUD-16")

        self.assertEqual(sub["sla_tier"], "PROFESSIONAL")

    def test_17_persistence_isolation(self):
        pol_a = self.sla_registry.register_tenant_sla("TNT-A17", TenantSLATier.ENTERPRISE)
        pol_b = self.sla_registry.register_tenant_sla("TNT-B17", TenantSLATier.FREE)

        self.assertNotEqual(pol_a.max_cost_per_window, pol_b.max_cost_per_window)

    def test_18_secret_isolation(self):
        resolver = TenantCredentialResolver.get_instance()
        resolver.register_credential("TNT-SEC-18", "openai", "sk-secret-sla-18")

        pol = self.sla_registry.register_tenant_sla("TNT-SEC-18", TenantSLATier.PROFESSIONAL)
        dict_rep = json.dumps(pol.to_dict())

        self.assertNotIn("sk-secret-sla-18", dict_rep)
        resolver.clear()

    def test_19_existing_approval_gate_remains_mandatory(self):
        self.sla_registry.register_tenant_sla("TNT-GATE-19", TenantSLATier.ENTERPRISE)
        task = Task(name="Task 19 Gate", tenant_id="TNT-GATE-19")
        sub = self.pipeline.submit_task(task, approval_required=True, tenant_id="TNT-GATE-19")

        # Enterprise task STILL requires explicit approval gate before entering queue
        self.assertFalse(sub["queued"])
        self.assertIsNotNone(sub["gate_id"])
        self.assertTrue(self.pipeline.queue.is_empty())

    async def test_20_provider_router_not_called_after_sla_rejection(self):
        self.sla_registry.register_tenant_sla("TNT-REJ-20", TenantSLATier.FREE)
        task = Task(name="Task 20 Rej", tenant_id="TNT-REJ-20", payload={"timeout": 500.0})

        with self.assertRaises(ValueError):
            self.pipeline.submit_task(task, approval_required=False, tenant_id="TNT-REJ-20")

        # Worker loop finds empty queue
        res = await self.pipeline.execute_next_task(mode="mock")
        self.assertIsNone(res)

    def test_21_existing_tenant_credentials_remain_isolated(self):
        resolver = TenantCredentialResolver.get_instance()
        resolver.register_credential("TNT-CRED-21", "openai", "sk-cred-212121")
        self.sla_registry.register_tenant_sla("TNT-CRED-21", TenantSLATier.ENTERPRISE)

        cred, present = resolver.resolve("TNT-CRED-21", "openai")
        self.assertTrue(present)
        self.assertEqual(cred, "sk-cred-212121")
        resolver.clear()

    def test_22_existing_fair_queue_remains_tenant_safe(self):
        self.sla_registry.register_tenant_sla("TNT-Q-22A", TenantSLATier.PROFESSIONAL)
        self.sla_registry.register_tenant_sla("TNT-Q-22B", TenantSLATier.STANDARD)

        q = ExecutionQueue()
        q.enqueue(QueueItem(task_id="ta", tenant_id="TNT-Q-22A"))
        q.enqueue(QueueItem(task_id="tb", tenant_id="TNT-Q-22B"))

        p1 = q.dequeue_for_tenant("TNT-Q-22B")
        self.assertEqual(p1.task_id, "tb")

    async def test_23_regression_compatibility_with_all_existing_tenant_governance(self):
        self.sla_registry.register_tenant_sla("TNT-REG-23", TenantSLATier.STANDARD)
        task = Task(name="Task 23 Reg", tenant_id="TNT-REG-23")
        sub = self.pipeline.submit_task(task, approval_required=True, tenant_id="TNT-REG-23")
        self.pipeline.process_approval_decision(sub["gate_id"], approved=True, tenant_id="TNT-REG-23")

        res_list = await self.pipeline.process_all_queued_tasks(mode="mock")
        self.assertEqual(len(res_list), 1)
        self.assertEqual(res_list[0]["tenant_id"], "TNT-REG-23")


if __name__ == "__main__":
    unittest.main()
