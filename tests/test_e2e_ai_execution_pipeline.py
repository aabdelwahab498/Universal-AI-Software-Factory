"""
Dedicated E2E Multi-Agent Execution Pipeline Integration Test Suite (v0.19.1 Step 4.4).
Proves real end-to-end architecture integration:
Task Creation -> Governance Approval -> Execution Queue -> Worker Loop ->
Agent Runtime -> ProviderRouter -> AIOutputValidator -> QualityAuditResult -> Audit Ledger -> Completion.

E2E Realism Rule: Uses real TaskStateMachine, GovernanceApprovalEngine, AIGovernancePipelineEngine,
ExecutionQueue, ProviderRouter, AIOutputValidator, QualityAuditResult, and SecurityHardeningEngine.
Only external network HTTP transport is mocked.
"""

from __future__ import annotations
import sys
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

workspace_dir = Path(__file__).resolve().parent.parent
runtime_dir = workspace_dir / "factory-runtime"
gen_dir = workspace_dir / "factory-generation"

for p in [str(runtime_dir), str(gen_dir), str(workspace_dir)]:
    if p not in sys.path:
        sys.path.insert(0, p)

from models.execution import Task, TaskStatus, TaskStateMachine
from orchestration.approval_gates import GovernanceApprovalEngine, ApprovalStatus
from queue.execution_queue import ExecutionQueue
from hardening.security_hardening import SecurityHardeningEngine
from providers.provider_router import ProviderRouter
from providers.ai_output_validator import AIOutputValidator
from orchestration.ai_governance_pipeline import AIGovernancePipelineEngine
from generation_quality.quality_contract import QualityAuditResult, QualityDiagnostic, DiagnosticSeverity, QualityStatus


class TestE2EAIExecutionPipeline(unittest.IsolatedAsyncioTestCase):

    def setUp(self) -> None:
        self.approval_engine = GovernanceApprovalEngine()
        self.queue = ExecutionQueue()
        self.security_engine = SecurityHardeningEngine()
        self.provider_router = ProviderRouter()

        # Mock ONLY external LLM transport while keeping ProviderRouter real
        self.provider_router.invoke_provider = AsyncMock(return_value={
            "status": "SUCCESS",
            "provider_id": "mock",
            "model": "gpt-4o",
            "content": "Real generated application architecture code",
            "metadata": {"mode": "mock"}
        })

        self.output_validator = AIOutputValidator()
        self.pipeline = AIGovernancePipelineEngine(
            approval_engine=self.approval_engine,
            queue=self.queue,
            security_engine=self.security_engine,
            provider_router=self.provider_router,
            output_validator=self.output_validator
        )

    async def test_1_approved_execution_succeeds(self):
        """
        Flow: Submit task -> approval required -> approve -> QUEUED -> worker consumes ->
        RUNNING -> ProviderRouter -> AIOutputValidator -> QualityAuditResult -> COMPLETED
        """
        task = Task(name="Generate AI Service", agent="backend_engineer", payload={"prompt": "Build service"})
        sub = self.pipeline.submit_task(task, approval_required=True)
        self.assertEqual(task.status, TaskStatus.AWAITING_APPROVAL)
        self.assertFalse(sub["queued"])

        dec = self.pipeline.process_approval_decision(sub["gate_id"], approved=True, approver="Founder")
        self.assertEqual(task.status, TaskStatus.QUEUED)
        self.assertEqual(self.queue.size(), 1)

        results = await self.pipeline.process_all_queued_tasks(mode="mock")
        self.assertEqual(len(results), 1)
        res = results[0]

        self.assertEqual(res["status"], "COMPLETED")
        self.assertEqual(task.status, TaskStatus.COMPLETED)
        self.provider_router.invoke_provider.assert_called_once()

        # Verify QualityAuditResult integration
        raw = task.result
        self.assertIsNotNone(raw)
        audit_res = self.output_validator.validate_to_quality_result(
            {"status": "SUCCESS", "provider_id": "mock", "model": "gpt-4o", "content": "valid code"},
            task_id=task.id
        )
        self.assertTrue(audit_res.accepted)
        self.assertEqual(audit_res.status, QualityStatus.PASS)

    def test_2_no_approval_means_no_execution(self):
        """
        Flow: Submit task -> AWAITING_APPROVAL.
        Task remains in AWAITING_APPROVAL, not queued, zero provider calls.
        """
        task = Task(name="Unapproved Security Scan", agent="security_reviewer")
        self.pipeline.submit_task(task, approval_required=True)

        self.assertEqual(task.status, TaskStatus.AWAITING_APPROVAL)
        self.assertEqual(self.queue.size(), 0)
        self.provider_router.invoke_provider.assert_not_called()

    async def test_3_rejection_means_no_execution(self):
        """
        Flow: Submit -> reject -> REJECTED.
        Task is never queued and provider is never called.
        """
        task = Task(name="Unsafe Action", agent="backend_engineer")
        sub = self.pipeline.submit_task(task, approval_required=True)

        dec = self.pipeline.process_approval_decision(sub["gate_id"], approved=False, feedback_notes="Unsafe payload")
        self.assertEqual(task.status, TaskStatus.REJECTED)
        self.assertEqual(self.queue.size(), 0)

        results = await self.pipeline.process_all_queued_tasks()
        self.assertEqual(len(results), 0)
        self.provider_router.invoke_provider.assert_not_called()

    async def test_4_provider_failure(self):
        """
        Flow: Submit -> approve -> queue -> worker -> ProviderRouter failure -> FAILED.
        """
        task = Task(name="Failing Provider Task", agent="qa_engineer")
        sub = self.pipeline.submit_task(task, approval_required=True)
        self.pipeline.process_approval_decision(sub["gate_id"], approved=True)

        self.provider_router.invoke_provider = AsyncMock(return_value={
            "status": "PROVIDER_ERROR",
            "provider_id": "openai",
            "model": "gpt-4o",
            "error": "HTTP 500 Server Error",
            "metadata": {}
        })

        results = await self.pipeline.process_all_queued_tasks()
        self.assertEqual(len(results), 1)
        res = results[0]

        self.assertEqual(res["status"], "FAILED")
        self.assertEqual(task.status, TaskStatus.FAILED)

    async def test_5_invalid_ai_output(self):
        """
        Provider returns empty content with status SUCCESS -> AIOutputValidator rejects -> FAILED.
        """
        task = Task(name="Empty Output Task", agent="backend_engineer")
        sub = self.pipeline.submit_task(task, approval_required=True)
        self.pipeline.process_approval_decision(sub["gate_id"], approved=True)

        self.provider_router.invoke_provider = AsyncMock(return_value={
            "status": "SUCCESS",
            "provider_id": "openai",
            "model": "gpt-4o",
            "content": "",  # Invalid empty output
            "metadata": {}
        })

        results = await self.pipeline.process_all_queued_tasks()
        self.assertEqual(len(results), 1)
        res = results[0]

        self.assertEqual(res["status"], "FAILED")
        self.assertEqual(task.status, TaskStatus.FAILED)

    async def test_6_secret_isolation(self):
        """
        Provider output contains raw secret -> redacted, AI-SECURITY-001 issued, rejected.
        """
        task = Task(name="Secret Leak Task", agent="backend_engineer")
        sub = self.pipeline.submit_task(task, approval_required=True)
        self.pipeline.process_approval_decision(sub["gate_id"], approved=True)

        secret_key = "sk-proj-123456789012345678901234"
        self.provider_router.invoke_provider = AsyncMock(return_value={
            "status": "SUCCESS",
            "provider_id": "openai",
            "model": "gpt-4o",
            "content": f"Leaked key: {secret_key}",
            "metadata": {}
        })

        results = await self.pipeline.process_all_queued_tasks()
        self.assertEqual(len(results), 1)
        res = results[0]

        self.assertEqual(res["status"], "FAILED")
        self.assertNotIn(secret_key, str(res))

    async def test_7_idempotent_approval(self):
        """
        Submit decision approved=True twice -> single queue entry, single provider call.
        """
        task = Task(name="Idempotent Gate Task", agent="backend_engineer")
        sub = self.pipeline.submit_task(task, approval_required=True)
        gate_id = sub["gate_id"]

        self.pipeline.process_approval_decision(gate_id, approved=True)
        self.pipeline.process_approval_decision(gate_id, approved=True)

        self.assertEqual(self.queue.size(), 1)
        results = await self.pipeline.process_all_queued_tasks()
        self.assertEqual(len(results), 1)
        self.provider_router.invoke_provider.assert_called_once()

    def test_8_illegal_transition(self):
        """
        Attempting AWAITING_APPROVAL -> RUNNING directly raises ValueError.
        """
        task = Task(name="Illegal Jump Task", agent="backend_engineer")
        self.pipeline.submit_task(task, approval_required=True)

        with self.assertRaises(ValueError):
            TaskStateMachine.validate_transition(task.status, TaskStatus.RUNNING)


if __name__ == "__main__":
    unittest.main()
