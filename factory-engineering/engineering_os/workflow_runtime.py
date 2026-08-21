# factory-engineering/engineering_os/workflow_runtime.py
"""Workflow Runtime - Generic execution engine supporting Sequential, Parallel, Loop, Compensation, Rollback."""

from __future__ import annotations
import uuid
import time
import asyncio
from enum import Enum
from typing import Dict, List, Any, Optional, Callable, Awaitable
from dataclasses import dataclass, field


class StepType(Enum):
    SEQUENTIAL = "SEQUENTIAL"
    PARALLEL = "PARALLEL"
    CONDITIONAL = "CONDITIONAL"
    LOOP = "LOOP"
    RETRY = "RETRY"
    ROLLBACK = "ROLLBACK"
    COMPENSATION = "COMPENSATION"
    TIMEOUT = "TIMEOUT"
    APPROVAL = "APPROVAL"
    CHECKPOINT = "CHECKPOINT"
    RESUME = "RESUME"
    PAUSE = "PAUSE"
    CANCEL = "CANCEL"
    BRANCH = "BRANCH"
    MERGE = "MERGE"


@dataclass
class WorkflowStep:
    step_id: str
    name: str
    step_type: StepType = StepType.SEQUENTIAL
    action: Optional[Callable[[Dict[str, Any]], Any]] = None
    compensation_action: Optional[Callable[[Dict[str, Any]], Any]] = None
    condition: Optional[Callable[[Dict[str, Any]], bool]] = None
    children: List[WorkflowStep] = field(default_factory=list)
    max_retries: int = 3
    timeout_sec: float = 60.0


class WorkflowState(Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    ROLLED_BACK = "ROLLED_BACK"


@dataclass
class Workflow:
    workflow_id: str
    name: str
    steps: List[WorkflowStep] = field(default_factory=list)
    context: Dict[str, Any] = field(default_factory=dict)
    state: WorkflowState = WorkflowState.PENDING
    checkpoints: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    history: List[Dict[str, Any]] = field(default_factory=list)
    created_at: float = field(default_factory=time.time)


class WorkflowRuntime:
    """Generic workflow runtime engine for engineering processes."""

    def __init__(self) -> None:
        self._workflows: Dict[str, Workflow] = {}

    def create_workflow(self, name: str, steps: Optional[List[WorkflowStep]] = None, initial_context: Optional[Dict[str, Any]] = None) -> Workflow:
        wf_id = f"wf-{uuid.uuid4().hex[:12]}"
        wf = Workflow(
            workflow_id=wf_id,
            name=name,
            steps=steps or [],
            context=initial_context or {}
        )
        self._workflows[wf_id] = wf
        return wf

    def get_workflow(self, workflow_id: str) -> Optional[Workflow]:
        return self._workflows.get(workflow_id)

    async def execute_workflow(self, workflow_id: str) -> Dict[str, Any]:
        wf = self.get_workflow(workflow_id)
        if not wf:
            raise ValueError(f"Workflow {workflow_id} not found")

        wf.state = WorkflowState.RUNNING
        executed_steps: List[WorkflowStep] = []

        try:
            for step in wf.steps:
                if wf.state == WorkflowState.PAUSED:
                    break
                await self._execute_step(wf, step)
                executed_steps.append(step)

            if wf.state != WorkflowState.PAUSED:
                wf.state = WorkflowState.COMPLETED

        except Exception as err:
            wf.state = WorkflowState.FAILED
            wf.history.append({"event": "error", "error": str(err), "time": time.time()})
            # Run compensation actions in reverse
            await self._rollback_executed_steps(wf, executed_steps)
            wf.state = WorkflowState.ROLLED_BACK
            raise err

        return wf.context

    async def _execute_step(self, wf: Workflow, step: WorkflowStep) -> None:
        # Checkpoint step state
        wf.checkpoints[step.step_id] = dict(wf.context)
        wf.history.append({"event": "step_start", "step_id": step.step_id, "name": step.name, "time": time.time()})

        if step.step_type == StepType.CONDITIONAL:
            if step.condition and not step.condition(wf.context):
                wf.history.append({"event": "step_skipped", "step_id": step.step_id, "time": time.time()})
                return

        if step.step_type == StepType.PARALLEL:
            tasks = [self._execute_step(wf, child) for child in step.children]
            await asyncio.gather(*tasks)
            return

        if step.action:
            retries = 0
            while retries <= step.max_retries:
                try:
                    res = step.action(wf.context)
                    if asyncio.iscoroutine(res):
                        res = await res
                    if isinstance(res, dict):
                        wf.context.update(res)
                    break
                except Exception as ex:
                    retries += 1
                    if retries > step.max_retries:
                        raise ex
                    await asyncio.sleep(0.05 * retries)

        wf.history.append({"event": "step_complete", "step_id": step.step_id, "time": time.time()})

    async def _rollback_executed_steps(self, wf: Workflow, steps: List[WorkflowStep]) -> None:
        for step in reversed(steps):
            if step.compensation_action:
                try:
                    res = step.compensation_action(wf.context)
                    if asyncio.iscoroutine(res):
                        await res
                    wf.history.append({"event": "compensation_executed", "step_id": step.step_id, "time": time.time()})
                except Exception as comp_err:
                    wf.history.append({"event": "compensation_failed", "step_id": step.step_id, "error": str(comp_err), "time": time.time()})

    def pause_workflow(self, workflow_id: str) -> bool:
        wf = self.get_workflow(workflow_id)
        if wf and wf.state == WorkflowState.RUNNING:
            wf.state = WorkflowState.PAUSED
            return True
        return False

    def resume_workflow(self, workflow_id: str) -> bool:
        wf = self.get_workflow(workflow_id)
        if wf and wf.state == WorkflowState.PAUSED:
            wf.state = WorkflowState.RUNNING
            return True
        return False
