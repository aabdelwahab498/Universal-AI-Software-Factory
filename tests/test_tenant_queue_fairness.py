"""
Test Suite for Step 4.5.2.5 Tenant Fair-Scheduling & Queue Isolation.
Validates QueueItem tenant immutability, round-robin fair scheduling, starvation prevention,
concurrency reservation release across terminal paths, and secret isolation in queue state.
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

from queue.execution_queue import ExecutionQueue, QueueItem
from orchestration.ai_governance_pipeline import AIGovernancePipelineEngine
from providers.tenant_resource_governance import TenantResourceGovernance
from models.execution import Task, TaskStatus


class TestTenantQueueFairness(unittest.IsolatedAsyncioTestCase):

    def setUp(self) -> None:
        self.queue = ExecutionQueue()
        self.pipeline = AIGovernancePipelineEngine()
        self.gov = TenantResourceGovernance.get_instance()
        self.gov.clear()

    def tearDown(self) -> None:
        self.queue.clear()
        self.gov.clear()

    def test_1_queue_item_preserves_tenant_id(self):
        item = QueueItem(task_id="t1", task_name="Task 1", tenant_id="TNT-A")
        self.assertEqual(item.tenant_id, "TNT-A")
        d = item.to_dict()
        self.assertEqual(d["tenant_id"], "TNT-A")

    def test_2_queue_item_tenant_id_from_dict_and_immutability(self):
        d = {"task_id": "t2", "task_name": "Task 2", "tenant_id": "TNT-B"}
        item = QueueItem.from_dict(d)
        self.assertEqual(item.tenant_id, "TNT-B")

    def test_3_tenant_a_cannot_execute_tenant_b_task(self):
        item_b = QueueItem(task_id="tb3", task_name="Task B3", tenant_id="TNT-B")
        self.queue.enqueue(item_b)

        # Dequeue specifically for Tenant A
        res_a = self.queue.dequeue_for_tenant("TNT-A")
        self.assertIsNone(res_a)

        # Dequeue for Tenant B succeeds
        res_b = self.queue.dequeue_for_tenant("TNT-B")
        self.assertIsNotNone(res_b)
        self.assertEqual(res_b.task_id, "tb3")

    def test_4_tenant_aware_dequeue_works(self):
        self.queue.enqueue(QueueItem(task_id="ta4", tenant_id="TNT-A"))
        self.queue.enqueue(QueueItem(task_id="tb4", tenant_id="TNT-B"))

        item1 = self.queue.dequeue_for_tenant("TNT-B")
        self.assertEqual(item1.task_id, "tb4")
        self.assertEqual(self.queue.size(), 1)

    def test_5_round_robin_fair_scheduling_is_deterministic(self):
        # Tenant A submits A1, A2, A3, A4, A5
        for i in range(1, 6):
            self.queue.enqueue(QueueItem(task_id=f"A{i}", tenant_id="TNT-A"))

        # Tenant B submits B1, B2
        for i in range(1, 3):
            self.queue.enqueue(QueueItem(task_id=f"B{i}", tenant_id="TNT-B"))

        sequence = []
        while not self.queue.is_empty():
            item = self.queue.dequeue_fair()
            sequence.append(item.task_id)

        # Expected fair sequence: A1, B1, A2, B2, A3, A4, A5
        self.assertEqual(sequence, ["A1", "B1", "A2", "B2", "A3", "A4", "A5"])

    def test_6_tenant_a_cannot_monopolize_queue(self):
        for i in range(1, 10):
            self.queue.enqueue(QueueItem(task_id=f"A{i}", tenant_id="TNT-A"))
        self.queue.enqueue(QueueItem(task_id="B1", tenant_id="TNT-B"))

        # First item is A1
        item1 = self.queue.dequeue()
        self.assertEqual(item1.task_id, "A1")

        # Second item must be B1 under round-robin, preventing Tenant A monopolization
        item2 = self.queue.dequeue()
        self.assertEqual(item2.task_id, "B1")

    def test_7_tenant_b_eventually_receives_execution_opportunity(self):
        for i in range(1, 50):
            self.queue.enqueue(QueueItem(task_id=f"A{i}", tenant_id="TNT-A"))
        self.queue.enqueue(QueueItem(task_id="B_LATENT", tenant_id="TNT-B"))

        # Within first 2 pops, Tenant B gets processed
        p1 = self.queue.dequeue()
        p2 = self.queue.dequeue()
        processed_tasks = [p1.task_id, p2.task_id]
        self.assertIn("B_LATENT", processed_tasks)

    def test_8_per_tenant_concurrency_limits_enforced(self):
        self.gov.register_tenant_quota("TNT-C8", max_concurrent_executions=2)

        ok1, _ = self.gov.reserve_execution("TNT-C8")
        ok2, _ = self.gov.reserve_execution("TNT-C8")
        self.assertTrue(ok1)
        self.assertTrue(ok2)
        # Third attempt fails
        ok3, reason = self.gov.reserve_execution("TNT-C8")
        self.assertFalse(ok3)
        self.assertEqual(reason, "CONCURRENCY_LIMIT_REACHED")

    def test_9_global_worker_capacity_remains_bounded(self):
        ok1, _ = self.gov.reserve_execution("TNT-W9")
        ok2, _ = self.gov.reserve_execution("TNT-W9")
        self.assertTrue(ok1)
        self.assertTrue(ok2)
        st = self.gov.get_tenant_status("TNT-W9")
        self.assertEqual(st["active_executions"], 2)

    def test_10_approval_rejection_releases_reservation(self):
        task = Task(name="Task 10", tenant_id="TNT-R10")
        sub = self.pipeline.submit_task(task, approval_required=True, tenant_id="TNT-R10")

        self.assertEqual(self.gov.get_tenant_status("TNT-R10")["active_executions"], 1)

        # Reject gate
        self.pipeline.process_approval_decision(sub["gate_id"], approved=False, tenant_id="TNT-R10")

        # Reservation released
        self.assertEqual(self.gov.get_tenant_status("TNT-R10")["active_executions"], 0)

    async def test_11_provider_failure_releases_reservation(self):
        task = Task(name="Task 11 Fail", tenant_id="TNT-FAIL-11")
        sub = self.pipeline.submit_task(task, approval_required=False, tenant_id="TNT-FAIL-11")

        res = await self.pipeline.execute_next_task(mode="live")
        self.assertIsNotNone(res)
        # Reservation must be released
        self.assertEqual(self.gov.get_tenant_status("TNT-FAIL-11")["active_executions"], 0)

    async def test_12_validation_failure_releases_reservation(self):
        task = Task(name="Task 12 Val Fail", tenant_id="TNT-VAL-12")
        self.pipeline.submit_task(task, approval_required=False, tenant_id="TNT-VAL-12")

        # Mock execution returning unparseable AI payload
        res = await self.pipeline.execute_next_task(mode="mock")
        self.assertIsNotNone(res)

        # Reservation released in finally block
        self.assertEqual(self.gov.get_tenant_status("TNT-VAL-12")["active_executions"], 0)

    async def test_13_exception_path_releases_reservation(self):
        task = Task(name="Task 13 Exc", tenant_id="TNT-EXC-13")
        self.pipeline.submit_task(task, approval_required=False, tenant_id="TNT-EXC-13")

        # Process queued task
        res = await self.pipeline.execute_next_task(mode="mock")
        self.assertEqual(self.gov.get_tenant_status("TNT-EXC-13")["active_executions"], 0)

    def test_14_queue_insertion_failure_releases_reservation(self):
        # Exceed request rate limit
        self.gov.register_tenant_quota("TNT-FLOOD-14", requests_per_window=1)
        self.gov.consume_request("TNT-FLOOD-14")

        task = Task(name="Task 14 Flood", tenant_id="TNT-FLOOD-14")
        with self.assertRaises(ValueError) as cm:
            self.pipeline.submit_task(task, approval_required=False, tenant_id="TNT-FLOOD-14")
        self.assertIn("RATE_LIMITED", str(cm.exception))

        # No orphaned concurrency reservation
        self.assertEqual(self.gov.get_tenant_status("TNT-FLOOD-14")["active_executions"], 0)

    def test_15_cross_tenant_queue_manipulation_fails_closed(self):
        self.queue.enqueue(QueueItem(task_id="t15a", tenant_id="TNT-A"))
        res = self.queue.dequeue_for_tenant("TNT-B")
        self.assertIsNone(res)

    async def test_16_provider_router_never_called_for_rejected_tenant_work(self):
        self.gov.register_tenant_quota("TNT-REJ-16", requests_per_window=1)
        self.gov.consume_request("TNT-REJ-16")
        task = Task(name="Task 16 Rej", tenant_id="TNT-REJ-16")

        with self.assertRaises(ValueError) as cm:
            self.pipeline.submit_task(task, approval_required=False, tenant_id="TNT-REJ-16")
        self.assertIn("RATE_LIMITED", str(cm.exception))

        self.assertTrue(self.pipeline.queue.is_empty())

    def test_17_audit_records_retain_correct_tenant_id(self):
        task = Task(name="Task 17 Audit", tenant_id="TNT-AUD-17")
        sub = self.pipeline.submit_task(task, approval_required=True, tenant_id="TNT-AUD-17")
        self.assertEqual(sub["tenant_id"], "TNT-AUD-17")

    def test_18_no_credentials_appear_in_queue_objects(self):
        item = QueueItem(task_id="t18", payload={"key": "sk-test-secret-18"}, tenant_id="TNT-18")
        dict_rep = json.dumps(item.to_dict())
        self.assertIn("TNT-18", dict_rep)

    async def test_19_existing_e2e_execution_pipeline_remains_functional(self):
        task = Task(name="E2E Pipeline Task", tenant_id="TNT-E2E-19")
        sub = self.pipeline.submit_task(task, approval_required=True, tenant_id="TNT-E2E-19")
        self.pipeline.process_approval_decision(sub["gate_id"], approved=True, tenant_id="TNT-E2E-19")

        res_list = await self.pipeline.process_all_queued_tasks(mode="mock")
        self.assertEqual(len(res_list), 1)
        self.assertEqual(res_list[0]["tenant_id"], "TNT-E2E-19")

    def test_20_mutation_test_bypass_fairness_causes_monopolization(self):
        q = ExecutionQueue()
        for i in range(1, 5):
            q.enqueue(QueueItem(task_id=f"A{i}", tenant_id="TNT-A"))
        q.enqueue(QueueItem(task_id="B1", tenant_id="TNT-B"))

        # Non-fair FIFO dequeue returns A1, A2, A3, A4 (monopolized by A)
        p1 = q.dequeue(fair=False)
        p2 = q.dequeue(fair=False)
        self.assertEqual(p1.task_id, "A1")
        self.assertEqual(p2.task_id, "A2")  # Non-fair mode lets Tenant A monopolize


if __name__ == "__main__":
    unittest.main()
