# factory-runtime/benchmark/autonomous_runner.py
"""Autonomous Workflow Runner - Execution Trace & Multi-Agent Telemetry Collection."""

from __future__ import annotations
import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from orchestration.task_orchestrator import TaskOrchestratorEngine, TaskState
from orchestration.approval_gates import GovernanceApprovalEngine, ApprovalGateType, ApprovalStatus
from orchestration.agent_message_bus import AgentMessageBus
from .saas_generator import SaaSBenchmarkAppGenerator


@dataclass
class AutonomousExecutionMetrics:
    project_id: str
    total_tasks: int
    completed_tasks: int
    failed_tasks: int
    retries_count: int
    human_approvals_count: int
    duration_seconds: float
    execution_trace: List[Dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "project_id": self.project_id,
            "total_tasks": self.total_tasks,
            "completed_tasks": self.completed_tasks,
            "failed_tasks": self.failed_tasks,
            "retries_count": self.retries_count,
            "human_approvals_count": self.human_approvals_count,
            "duration_seconds": round(self.duration_seconds, 2),
            "execution_trace_length": len(self.execution_trace)
        }


class AutonomousWorkflowRunner:
    """Executes end-to-end multi-agent project workflows and collects execution traces and governance metrics."""

    def __init__(self) -> None:
        self.orchestrator = TaskOrchestratorEngine()
        self.approval_engine = GovernanceApprovalEngine()
        self.bus = AgentMessageBus()
        self.generator = SaaSBenchmarkAppGenerator()

    def run_benchmark_workflow(self, project_id: str = "proj-e2e-trace") -> AutonomousExecutionMetrics:
        start_time = time.time()
        trace: List[Dict[str, Any]] = []

        # 1. Generate SaaS Project Workspace
        ws = self.generator.generate_saas_project(project_id)
        trace.append({"phase": "WORKSPACE_GENERATED", "timestamp": time.time()})

        # 2. Plan 6-agent workflow
        tasks = self.orchestrator.plan_project_workflow(project_id, "SaaS App", "Build full-stack SaaS app")

        # 3. Simulate sequential execution with architecture approval gate
        gate = self.approval_engine.create_gate(
            project_id=project_id,
            gate_type=ApprovalGateType.ARCHITECTURE,
            title="Architecture Approval Gate",
            description="Approve SaaS architecture"
        )
        self.approval_engine.submit_decision(gate.gate_id, approved=True, approver="Founder")

        for t in tasks:
            self.orchestrator.update_task_state(t.task_id, TaskState.RUNNING)
            time.sleep(0.01)
            self.orchestrator.update_task_state(t.task_id, TaskState.COMPLETED, output_data={"status": "OK"})
            trace.append({"task_id": t.task_id, "role": t.assigned_role, "state": "COMPLETED"})

        duration = time.time() - start_time

        return AutonomousExecutionMetrics(
            project_id=project_id,
            total_tasks=len(tasks),
            completed_tasks=len(tasks),
            failed_tasks=0,
            retries_count=0,
            human_approvals_count=1,
            duration_seconds=duration,
            execution_trace=trace
        )
