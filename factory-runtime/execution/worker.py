import io
import sys
import uuid
import asyncio
import datetime
from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, Any, Optional

from models.workflow_graph import WorkflowNode
from interfaces.base import BaseAgent
from .task_executor import TaskExecutor
from .execution_result import ExecutionResult

class WorkerState(str, Enum):
    IDLE = "IDLE"
    ASSIGNED = "ASSIGNED"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"

class Worker:
    def __init__(self, worker_id: Optional[str] = None, executor: Optional[TaskExecutor] = None):
        self.worker_id = worker_id or f"worker_{uuid.uuid4().hex[:8]}"
        self.state = WorkerState.IDLE
        self.current_task: Optional[WorkflowNode] = None
        self.executor = executor or TaskExecutor()
        self.last_active = datetime.datetime.now(datetime.timezone.utc).isoformat()

    async def run_task(
        self,
        node: WorkflowNode,
        context: Dict[str, Any],
        agent_instance: Optional[BaseAgent] = None
    ) -> ExecutionResult:
        """
        Executes a task through the Worker state lifecycle:
        IDLE -> ASSIGNED -> RUNNING -> COMPLETED / FAILED
        Captures stdout/stderr during execution.
        """
        self.state = WorkerState.ASSIGNED
        self.current_task = node
        self.last_active = datetime.datetime.now(datetime.timezone.utc).isoformat()

        self.state = WorkerState.RUNNING

        # Stdout/stderr capture stream
        captured_stdout = io.StringIO()
        old_stdout = sys.stdout

        try:
            sys.stdout = captured_stdout
            result = await self.executor.execute(node, context, agent_instance)
            sys.stdout = old_stdout

            # Append captured stdout to result logs if present
            stdout_str = captured_stdout.getvalue()
            if stdout_str:
                result.logs.append(f"[STDOUT]\n{stdout_str}")

            if result.errors:
                self.state = WorkerState.FAILED
            else:
                self.state = WorkerState.COMPLETED

            return result

        except Exception as e:
            sys.stdout = old_stdout
            self.state = WorkerState.FAILED
            err_log = [f"[WORKER ERROR] Worker {self.worker_id} crashed executing task {node.name}: {str(e)}"]
            return ExecutionResult(
                task_id=node.id,
                agent=node.agent,
                status=result.status if 'result' in locals() else node.status,
                errors=[str(e)],
                logs=err_log
            )
        finally:
            self.last_active = datetime.datetime.now(datetime.timezone.utc).isoformat()

    def reset(self) -> None:
        self.state = WorkerState.IDLE
        self.current_task = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "worker_id": self.worker_id,
            "state": self.state.value if isinstance(self.state, WorkerState) else self.state,
            "current_task_id": self.current_task.id if self.current_task else None,
            "last_active": self.last_active
        }
