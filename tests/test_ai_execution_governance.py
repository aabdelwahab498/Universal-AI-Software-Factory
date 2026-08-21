"""
Tests for AI Execution Pipeline & Governance Approval Gates (v0.19.1 Step 4.3).
Validates TaskStateMachine, GovernanceApprovalEngine, ExecutionQueue,
SecurityHardeningEngine, AIGovernancePipelineEngine, idempotency, audit trail,
and the critical invariant: NO APPROVAL -> NO EXECUTION.
"""

from __future__ import annotations
import sys
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch, MagicMock

workspace_dir = Path(__file__).resolve().parent.parent
runtime_dir = workspace_dir / "factory-runtime"
gen_dir = workspace_dir / "factory-generation"

for p in [str(runtime_dir), str(gen_dir), str(workspace_dir)]:
    if p not in sys.path:
        sys.path.insert(0, p)

from models.execution import Task, TaskStatus, TaskStateMachine
from orchestration.approval_gates import GovernanceApprovalEngine, ApprovalGateType, ApprovalStatus
from queue.execution_queue import ExecutionQueue
from hardening.security_hardening import SecurityHardeningEngine
from providers.provider_router import ProviderRouter
from providers.ai_output_validator import AIOutputValidator
from orchestration.ai_governance_pipeline import AIGovernancePipelineEngine


class TestAIExecutionGovernance(unittest.IsolatedAsyncioTestCase):

    def setUp(self) -> None:
        self.approval_engine = GovernanceApprovalEngine()
        self.queue = ExecutionQueue()
        self.security_engine = SecurityHardeningEngine()
        self.mock_router = ProviderRouter()
        self.mock_router.invoke_provider = AsyncMock(return_value={
            "status": "SUCCESS",
            "provider_id": "mock",
            "model": "gpt-4o",
            "content": "Valid generated code output",
            "metadata": {"mode": "mock"}
        })
        self.validator = AIOutputValidator()
        self.engine = AIGovernancePipelineEngine(
            approval_engine=self.approval_engine,
            queue=self.queue,
            security_engine=self.security_engine,
            provider_router=self.mock_router,
            output_validator=self.validator
        )

    def test_1_task_creation_and_submission(self):
        task = Task(name="Generate Service", agent="backend_engineer")
        res = self.engine.submit_task(task, approval_required=True)
        self.assertEqual(res["status"], "AWAITING_APPROVAL")
        self.assertIsNotNone(res["gate_id"])
        self.assertFalse(res["queued"])

    def test_2_approval_required_task_enters_awaiting_approval(self):
        task = Task(name="Security Task", agent="security_reviewer")
        self.engine.submit_task(task, approval_required=True)
        self.assertEqual(task.status, TaskStatus.AWAITING_APPROVAL)
        self.assertEqual(self.queue.size(), 0)

    async def test_3_approved_task_enters_queued(self):
        task = Task(name="DB Migration", agent="backend_engineer")
        sub = self.engine.submit_task(task, approval_required=True)
        gate_id = sub["gate_id"]

        dec = self.engine.process_approval_decision(gate_id, approved=True, approver="Founder")
        self.assertEqual(dec["status"], "QUEUED")
        self.assertTrue(dec["queued"])
        self.assertEqual(self.queue.size(), 1)

    async def test_4_approved_task_eventually_running(self):
        task = Task(name="UI Component", agent="frontend_engineer", payload={"prompt": "Build login form"})
        sub = self.engine.submit_task(task, approval_required=True)
        self.engine.process_approval_decision(sub["gate_id"], approved=True)

        exec_res = await self.engine.execute_next_task(mode="mock")
        self.assertIsNotNone(exec_res)
        self.assertEqual(exec_res["status"], "COMPLETED")
        self.mock_router.invoke_provider.assert_called_once()

    def test_5_rejected_task_never_reaches_queue(self):
        task = Task(name="Dangerous Task", agent="backend_engineer")
        sub = self.engine.submit_task(task, approval_required=True)
        gate_id = sub["gate_id"]

        dec = self.engine.process_approval_decision(gate_id, approved=False, feedback_notes="Security concern")
        self.assertEqual(dec["status"], "REJECTED")
        self.assertFalse(dec["queued"])
        self.assertEqual(self.queue.size(), 0)

    async def test_6_rejected_task_never_calls_provider(self):
        task = Task(name="Unapproved Task", agent="qa_engineer")
        sub = self.engine.submit_task(task, approval_required=True)
        self.engine.process_approval_decision(sub["gate_id"], approved=False)

        exec_res = await self.engine.execute_next_task()
        self.assertIsNone(exec_res)
        self.mock_router.invoke_provider.assert_not_called()

    def test_7_approval_after_rejection_is_rejected(self):
        task = Task(name="Reject Test", agent="backend_engineer")
        sub = self.engine.submit_task(task, approval_required=True)
        gate_id = sub["gate_id"]

        self.engine.process_approval_decision(gate_id, approved=False)
        with self.assertRaises(ValueError):
            self.engine.process_approval_decision(gate_id, approved=True)

    def test_8_rejection_after_approval_is_rejected(self):
        task = Task(name="Approve Test", agent="backend_engineer")
        sub = self.engine.submit_task(task, approval_required=True)
        gate_id = sub["gate_id"]

        self.engine.process_approval_decision(gate_id, approved=True)
        with self.assertRaises(ValueError):
            self.engine.process_approval_decision(gate_id, approved=False)

    def test_9_duplicate_approval_is_safe_idempotent(self):
        task = Task(name="Idempotent Approve", agent="backend_engineer")
        sub = self.engine.submit_task(task, approval_required=True)
        gate_id = sub["gate_id"]

        d1 = self.engine.process_approval_decision(gate_id, approved=True)
        d2 = self.engine.process_approval_decision(gate_id, approved=True)
        self.assertEqual(d1["status"], "QUEUED")
        self.assertEqual(d2["status"], "QUEUED")

    def test_10_duplicate_rejection_is_safe_idempotent(self):
        task = Task(name="Idempotent Reject", agent="backend_engineer")
        sub = self.engine.submit_task(task, approval_required=True)
        gate_id = sub["gate_id"]

        d1 = self.engine.process_approval_decision(gate_id, approved=False)
        d2 = self.engine.process_approval_decision(gate_id, approved=False)
        self.assertEqual(d1["status"], "REJECTED")
        self.assertEqual(d2["status"], "REJECTED")

    async def test_11_duplicate_execution_does_not_invoke_provider_twice(self):
        task = Task(name="Single Exec", agent="backend_engineer")
        sub = self.engine.submit_task(task, approval_required=True)
        self.engine.process_approval_decision(sub["gate_id"], approved=True)

        res1 = await self.engine.execute_next_task()
        self.assertIsNotNone(res1)
        res2 = await self.engine.execute_next_task()
        self.assertIsNone(res2)
        self.mock_router.invoke_provider.assert_called_once()

    def test_12_invalid_state_transition_rejected(self):
        with self.assertRaises(ValueError):
            TaskStateMachine.validate_transition(TaskStatus.AWAITING_APPROVAL, TaskStatus.RUNNING)
        with self.assertRaises(ValueError):
            TaskStateMachine.validate_transition(TaskStatus.REJECTED, TaskStatus.RUNNING)
        with self.assertRaises(ValueError):
            TaskStateMachine.validate_transition(TaskStatus.COMPLETED, TaskStatus.RUNNING)

    def test_13_audit_event_created_for_approval(self):
        task = Task(name="Audit Task", agent="backend_engineer")
        sub = self.engine.submit_task(task, approval_required=True)
        with patch.object(self.security_engine, "log_audit_event") as mock_audit:
            self.engine.process_approval_decision(sub["gate_id"], approved=True)
            mock_audit.assert_any_call(
                agent_id="backend_engineer",
                agent_role="backend_engineer",
                action="approval_granted",
                resource=f"task/{task.id}",
                status="ALLOWED",
                output_text=f"Gate {sub['gate_id']} approved by Founder"
            )

    def test_14_audit_event_created_for_rejection(self):
        task = Task(name="Audit Reject", agent="backend_engineer")
        sub = self.engine.submit_task(task, approval_required=True)
        with patch.object(self.security_engine, "log_audit_event") as mock_audit:
            self.engine.process_approval_decision(sub["gate_id"], approved=False, feedback_notes="Policy fail")
            mock_audit.assert_any_call(
                agent_id="backend_engineer",
                agent_role="backend_engineer",
                action="approval_rejected",
                resource=f"task/{task.id}",
                status="DENIED",
                output_text=f"Gate {sub['gate_id']} rejected by Founder: Policy fail"
            )

    async def test_15_audit_event_created_for_execution_start(self):
        task = Task(name="Audit Start", agent="backend_engineer")
        sub = self.engine.submit_task(task, approval_required=True)
        self.engine.process_approval_decision(sub["gate_id"], approved=True)

        with patch.object(self.security_engine, "log_audit_event") as mock_audit:
            await self.engine.execute_next_task()
            mock_audit.assert_any_call(
                agent_id="backend_engineer",
                agent_role="backend_engineer",
                action="execution_started",
                resource=f"task/{task.id}",
                status="ALLOWED",
                output_text=f"Task {task.id} execution started in mode 'mock'"
            )

    async def test_16_audit_event_created_for_execution_completion(self):
        task = Task(name="Audit Complete", agent="backend_engineer")
        sub = self.engine.submit_task(task, approval_required=True)
        self.engine.process_approval_decision(sub["gate_id"], approved=True)

        with patch.object(self.security_engine, "log_audit_event") as mock_audit:
            await self.engine.execute_next_task()
            mock_audit.assert_any_call(
                agent_id="backend_engineer",
                agent_role="backend_engineer",
                action="execution_completed",
                resource=f"task/{task.id}",
                status="ALLOWED",
                output_text=f"Task {task.id} completed successfully"
            )

    async def test_17_provider_invoked_only_after_governance_gate(self):
        task = Task(name="Gate Order Task", agent="solution_architect")
        sub = self.engine.submit_task(task, approval_required=True)
        # Verify provider has NOT been called before approval
        self.mock_router.invoke_provider.assert_not_called()
        self.engine.process_approval_decision(sub["gate_id"], approved=True)
        # Verify provider has still NOT been called before dequeueing
        self.mock_router.invoke_provider.assert_not_called()
        await self.engine.execute_next_task()
        # Now provider IS called after dequeueing
        self.mock_router.invoke_provider.assert_called_once()

    async def test_18_output_validator_remains_in_execution_path(self):
        task = Task(name="Validator Path Task", agent="qa_engineer")
        sub = self.engine.submit_task(task, approval_required=True)
        self.engine.process_approval_decision(sub["gate_id"], approved=True)

        with patch.object(self.validator, "validate_payload", wraps=self.validator.validate_payload) as mock_val:
            await self.engine.execute_next_task()
            mock_val.assert_called_once()

    def test_19_provider_credentials_never_appear_in_audit_data(self):
        secret = "sk-proj-123456789012345678901234"
        entry = self.security_engine.log_audit_event(
            agent_id="backend_engineer",
            agent_role="backend_engineer",
            action="execution_queued",
            resource="task/t-1",
            status="ALLOWED",
            output_text=f"Task config contains key={secret}"
        )
        self.assertNotIn(secret, entry.redacted_output)
        self.assertIn("[REDACTED_SECRET]", entry.redacted_output)

    async def test_20_mutation_bypass_governance_gate_fails(self):
        task = Task(name="Mutation Bypass Task", agent="backend_engineer")
        self.engine.submit_task(task, approval_required=True)
        # Mutation Attempt 1: Try invalid direct transition AWAITING_APPROVAL -> RUNNING
        with self.assertRaises(ValueError):
            TaskStateMachine.validate_transition(task.status, TaskStatus.RUNNING)

        # Mutation Attempt 2: Bypassing approval decision step leave task in AWAITING_APPROVAL
        res = await self.engine.execute_next_task()
        self.assertIsNone(res)
        self.mock_router.invoke_provider.assert_not_called()


if __name__ == "__main__":
    unittest.main()
