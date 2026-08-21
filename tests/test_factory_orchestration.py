# tests/test_factory_orchestration.py
"""Comprehensive Test Suite for Universal AI Software Factory v0.20.6 - Multi-Agent Orchestration Engine."""

import sys
import os
import unittest
import tempfile
from pathlib import Path

# Add factory-runtime and workspace root to sys.path
workspace_dir = Path(__file__).resolve().parent.parent
runtime_dir = workspace_dir / "factory-runtime"

if str(runtime_dir) not in sys.path:
    sys.path.insert(0, str(runtime_dir))
if str(workspace_dir) not in sys.path:
    sys.path.insert(0, str(workspace_dir))

from orchestration.agent_roles import AgentRoleRegistry
from orchestration.task_orchestrator import TaskOrchestratorEngine, TaskState
from orchestration.agent_message_bus import AgentMessageBus
from orchestration.approval_gates import GovernanceApprovalEngine, ApprovalGateType, ApprovalStatus
from orchestration.quality_governance import QualityGovernanceLoop
from intelligence.persistent_memory import PersistentIntelligenceMemory


class TestFactoryOrchestration(unittest.TestCase):

    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmp_dir.name, "test_orchestration_intel.db")
        self.memory = PersistentIntelligenceMemory(db_path=self.db_path)

    def tearDown(self):
        try:
            self.tmp_dir.cleanup()
        except Exception:
            pass

    def test_agent_role_registry(self):
        registry = AgentRoleRegistry()
        roles = registry.list_roles()
        self.assertEqual(len(roles), 6)

        pa_role = registry.get_role("product_analyst")
        self.assertIsNotNone(pa_role)
        self.assertIn("user_stories", pa_role.primary_responsibilities)

        sec_role = registry.get_role("security_reviewer")
        self.assertIsNotNone(sec_role)
        self.assertIn("vulnerability_detection", sec_role.primary_responsibilities)

    def test_task_orchestrator_engine(self):
        orchestrator = TaskOrchestratorEngine()
        tasks = orchestrator.plan_project_workflow("proj-100", "Mishkat SaaS", "Build multi-tenant SaaS application")
        self.assertEqual(len(tasks), 6)

        executable = orchestrator.get_executable_tasks("proj-100")
        self.assertEqual(len(executable), 1)  # Only Requirements Analysis has no dependencies
        self.assertEqual(executable[0].assigned_role, "product_analyst")

        # Complete first task
        orchestrator.update_task_state(executable[0].task_id, TaskState.COMPLETED, output_data={"prd": "Completed PRD"})

        # Next executable should be Architecture task
        next_exec = orchestrator.get_executable_tasks("proj-100")
        self.assertEqual(len(next_exec), 1)
        self.assertEqual(next_exec[0].assigned_role, "solution_architect")

    def test_agent_message_bus(self):
        bus = AgentMessageBus()
        msg = bus.publish_message(
            project_id="proj-100",
            sender_role="product_analyst",
            recipient_role="solution_architect",
            topic="CONTEXT",
            content={"user_stories_count": 5}
        )
        self.assertIsNotNone(msg.message_id)

        arch_messages = bus.get_messages_for_role("proj-100", "solution_architect")
        self.assertEqual(len(arch_messages), 1)
        self.assertEqual(arch_messages[0].sender_role, "product_analyst")

        ctx = bus.get_shared_context("proj-100")
        self.assertIn("product_analyst:context", ctx)

    def test_governance_approval_engine(self):
        engine = GovernanceApprovalEngine()
        gate = engine.create_gate(
            project_id="proj-100",
            gate_type=ApprovalGateType.ARCHITECTURE,
            title="Architecture Review Gate",
            description="Approve system design for Mishkat SaaS"
        )
        self.assertEqual(gate.status, ApprovalStatus.PENDING)

        pending = engine.get_pending_gates("proj-100")
        self.assertEqual(len(pending), 1)

        updated = engine.submit_decision(gate.gate_id, approved=True, approver="Founder", feedback_notes="Approved design")
        self.assertEqual(updated.status, ApprovalStatus.APPROVED)
        self.assertEqual(updated.approver, "Founder")

    def test_quality_governance_loop(self):
        gov = QualityGovernanceLoop(memory=self.memory)
        tasks_summary = [
            {"assigned_role": "product_analyst", "state": "COMPLETED"},
            {"assigned_role": "solution_architect", "state": "COMPLETED"},
            {"assigned_role": "backend_engineer", "state": "COMPLETED"}
        ]
        retro = gov.evaluate_project_retrospective("proj-100", tasks_summary)
        self.assertEqual(retro.success_rate, 100.0)
        self.assertEqual(retro.failed_tasks, 0)
        self.assertGreater(len(retro.identified_improvements), 0)


if __name__ == "__main__":
    unittest.main()
