"""
Test Suite for Step 4.5.2.1 Tenant Isolation & Identity Boundary.
Validates TenantContext immutability, tenant identity propagation across
Control Plane, Governance, Queue, Worker, ProviderRouter, and Audit Ledger,
as well as cross-tenant denial attack vectors.
"""

from __future__ import annotations
import os
import sys
import unittest
from pathlib import Path

workspace_dir = Path(__file__).resolve().parent.parent
runtime_dir = workspace_dir / "factory-runtime"
gen_dir = workspace_dir / "factory-generation"

for p in [str(runtime_dir), str(gen_dir), str(workspace_dir)]:
    if p not in sys.path:
        sys.path.insert(0, p)

from models.execution import Task, TaskStatus, TenantContext
from queue.execution_queue import ExecutionQueue, QueueItem
from orchestration.approval_gates import GovernanceApprovalEngine, ApprovalGateType
from orchestration.ai_governance_pipeline import AIGovernancePipelineEngine
from hardening.security_hardening import SecurityHardeningEngine
from providers.provider_router import ProviderRouter
from providers.ai_output_validator import AIOutputValidator


class TestTenantIsolationBoundary(unittest.IsolatedAsyncioTestCase):

    def setUp(self) -> None:
        self.pipeline = AIGovernancePipelineEngine()

    def test_1_tenant_context_creation_valid(self):
        ctx = TenantContext(tenant_id="TNT-ACME-001", subject_id="usr-123", organization_id="org-acme")
        self.assertEqual(ctx.tenant_id, "TNT-ACME-001")
        self.assertEqual(ctx.subject_id, "usr-123")
        self.assertEqual(ctx.organization_id, "org-acme")

    def test_2_missing_tenant_id_rejected(self):
        with self.assertRaises(ValueError):
            TenantContext(tenant_id="")
        with self.assertRaises(ValueError):
            TenantContext(tenant_id="INVALID")

    def test_3_tenant_a_execution_preserves_tenant_id(self):
        task = Task(name="Tenant A Task", tenant_id="TNT-A")
        self.assertEqual(task.tenant_id, "TNT-A")
        sub = self.pipeline.submit_task(task, tenant_id="TNT-A")
        self.assertEqual(sub["tenant_id"], "TNT-A")

    def test_4_queued_task_preserves_tenant_id(self):
        task = Task(name="Direct Queue Task", tenant_id="TNT-A")
        sub = self.pipeline.submit_task(task, approval_required=False, tenant_id="TNT-A")
        self.assertTrue(sub["queued"])
        self.assertEqual(sub["tenant_id"], "TNT-A")

        q_item = self.pipeline.queue.peek()
        self.assertIsNotNone(q_item)
        self.assertEqual(q_item.tenant_id, "TNT-A")

    async def test_5_worker_preserves_tenant_id(self):
        task = Task(name="Worker Tenant Task", tenant_id="TNT-A")
        self.pipeline.submit_task(task, approval_required=False, tenant_id="TNT-A")
        results = await self.pipeline.process_all_queued_tasks(mode="mock")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["tenant_id"], "TNT-A")

    def test_6_tenant_a_cannot_approve_tenant_b_gate(self):
        task_b = Task(name="Tenant B Task", tenant_id="TNT-B")
        sub_b = self.pipeline.submit_task(task_b, tenant_id="TNT-B")
        gate_b = sub_b["gate_id"]

        # Tenant A attempts to approve Tenant B's gate
        with self.assertRaises(PermissionError) as cm:
            self.pipeline.process_approval_decision(gate_b, approved=True, approver="Attacker-A", tenant_id="TNT-A")
        self.assertIn("Cross-tenant approval denied", str(cm.exception))

    def test_7_tenant_a_can_approve_tenant_a_gate(self):
        task_a = Task(name="Tenant A Task", tenant_id="TNT-A")
        sub_a = self.pipeline.submit_task(task_a, tenant_id="TNT-A")
        gate_a = sub_a["gate_id"]

        res = self.pipeline.process_approval_decision(gate_a, approved=True, approver="Admin-A", tenant_id="TNT-A")
        self.assertTrue(res["queued"])
        self.assertEqual(res["tenant_id"], "TNT-A")

    def test_8_missing_tenant_context_cannot_approve_gate(self):
        task_b = Task(name="Tenant B Task", tenant_id="TNT-B")
        sub_b = self.pipeline.submit_task(task_b, tenant_id="TNT-B")
        gate_b = sub_b["gate_id"]

        with self.assertRaises(PermissionError):
            self.pipeline.process_approval_decision(gate_b, approved=True, approver="Unknown", tenant_id="TNT-REJECTED")

    def test_9_tenant_a_audit_event_contains_tenant_a_identity(self):
        sec = SecurityHardeningEngine()
        entry = sec.log_audit_event("agent-1", "backend_engineer", "create_file", "app.py", "ALLOWED", tenant_id="TNT-A")
        self.assertEqual(entry.tenant_id, "TNT-A")
        self.assertEqual(entry.to_dict()["tenant_id"], "TNT-A")

    def test_10_tenant_b_audit_event_contains_tenant_b_identity(self):
        sec = SecurityHardeningEngine()
        entry = sec.log_audit_event("agent-2", "security_reviewer", "scan", "repo", "ALLOWED", tenant_id="TNT-B")
        self.assertEqual(entry.tenant_id, "TNT-B")
        self.assertEqual(entry.to_dict()["tenant_id"], "TNT-B")

    def test_11_tenant_a_execution_cannot_be_represented_as_tenant_b(self):
        task_a = Task(name="Task A", tenant_id="TNT-A")
        task_dict = task_a.to_dict()
        self.assertEqual(task_dict["tenant_id"], "TNT-A")
        self.assertNotEqual(task_dict["tenant_id"], "TNT-B")

    def test_12_tenant_context_cannot_be_mutated_after_task_creation(self):
        task = Task(name="Immutable Task", tenant_id="TNT-A")
        with self.assertRaises(ValueError) as cm:
            task.tenant_id = "TNT-MUTATED"
        self.assertIn("Task tenant_id is immutable", str(cm.exception))

    async def test_13_provider_invocation_receives_correct_tenant_context(self):
        task = Task(name="Provider Context Task", tenant_id="TNT-A")
        self.pipeline.submit_task(task, approval_required=False, tenant_id="TNT-A")
        results = await self.pipeline.process_all_queued_tasks(mode="mock")
        self.assertEqual(results[0]["tenant_id"], "TNT-A")

    async def test_14_missing_tenant_context_cannot_reach_provider_router(self):
        q_item = QueueItem(task_id="t-bad", task_name="Bad Task", tenant_id="TNT-REJECTED")
        self.pipeline.queue.enqueue(q_item)

        with self.assertRaises(ValueError) as cm:
            await self.pipeline.execute_next_task(mode="mock")
        self.assertIn("Worker cannot execute task", str(cm.exception))

    async def test_15_cross_tenant_execution_attempt_is_rejected(self):
        # Create task bound to TNT-A in engine
        task_a = Task(id="t-mismatch", name="Task A", tenant_id="TNT-A")
        self.pipeline.tasks[task_a.id] = task_a

        # Enqueue item under TNT-B for same task_id
        q_item_b = QueueItem(task_id="t-mismatch", task_name="Task A", tenant_id="TNT-B")
        self.pipeline.queue.enqueue(q_item_b)

        with self.assertRaises(ValueError) as cm:
            await self.pipeline.execute_next_task(mode="mock")
        self.assertIn("Cross-tenant execution attempt rejected", str(cm.exception))

    def test_16_existing_no_approval_means_no_execution_invariant(self):
        task = Task(name="Governance Invariant Task", tenant_id="TNT-A")
        sub = self.pipeline.submit_task(task, approval_required=True)
        self.assertEqual(sub["status"], "AWAITING_APPROVAL")
        self.assertTrue(self.pipeline.queue.is_empty())

    def test_17_existing_secret_masking_invariant(self):
        sec = SecurityHardeningEngine()
        raw = "My OpenAI key is sk-123456789012345678901234 and Gemini key is AIzaSy12345678901234567890"
        masked = sec.mask_secrets(raw)
        self.assertNotIn("sk-123456789012345678901234", masked)
        self.assertNotIn("AIzaSy12345678901234567890", masked)
        self.assertIn("[REDACTED_SECRET]", masked)

    def test_18_existing_ai_output_contract(self):
        validator = AIOutputValidator()
        raw = {"status": "SUCCESS", "provider_id": "mock", "model": "mock-v1", "content": "valid payload"}
        res = validator.validate_payload(raw, task_id="t-contract")
        self.assertEqual(res.status, "SUCCESS")

    async def test_19_existing_e2e_pipeline(self):
        task = Task(name="E2E Pipeline Task", tenant_id="TNT-E2E")
        sub = self.pipeline.submit_task(task, approval_required=True, tenant_id="TNT-E2E")
        self.pipeline.process_approval_decision(sub["gate_id"], approved=True, tenant_id="TNT-E2E")
        results = await self.pipeline.process_all_queued_tasks(mode="mock")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["status"], "COMPLETED")
        self.assertEqual(results[0]["tenant_id"], "TNT-E2E")

    def test_20_attack_vector_tenant_submission_mismatch(self):
        task_a = Task(name="Task A", tenant_id="TNT-A")
        with self.assertRaises(ValueError) as cm:
            self.pipeline.submit_task(task_a, tenant_id="TNT-B")
        self.assertIn("conflicts with submission tenant_id", str(cm.exception))


if __name__ == "__main__":
    unittest.main()
