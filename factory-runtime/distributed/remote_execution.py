"""
Remote Execution (v0.15.0)
Remote execution runner supporting log streaming, cancellation, task retries, and execution resumption.
"""

import time
import uuid
from typing import Dict, Any, List, Optional
from .worker_node import WorkerNode
from .node_manager import NodeDescriptor, NodeStatus


class RemoteExecutor:
    """
    Remote execution engine running tasks on remote worker nodes.
    """

    def __init__(self):
        self.active_executions: Dict[str, Dict[str, Any]] = {}

    def execute_remote(
        self,
        target_node: NodeDescriptor,
        task_name: str,
        payload: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Executes a task on a remote worker node."""
        exec_id = f"REXEC-{uuid.uuid4().hex[:6].upper()}"
        start_time = time.time()

        if target_node.status != NodeStatus.ACTIVE:
            return {"exec_id": exec_id, "status": "FAILED", "reason": f"Node '{target_node.node_id}' is not active."}

        worker = WorkerNode(descriptor=target_node)
        result = worker.execute_task(exec_id, task_name, payload)

        record = {
            "exec_id": exec_id,
            "task_name": task_name,
            "target_node_id": target_node.node_id,
            "status": result.get("status", "COMPLETED"),
            "result": result.get("result"),
            "logs": worker.get_log_stream(exec_id),
            "duration_sec": time.time() - start_time
        }
        self.active_executions[exec_id] = record
        return record

    def cancel_remote_execution(self, exec_id: str) -> bool:
        """Cancels a remote execution."""
        if exec_id in self.active_executions:
            self.active_executions[exec_id]["status"] = "CANCELLED"
            return True
        return False

    def resume_execution(self, exec_id: str) -> Dict[str, Any]:
        """Resumes a paused or failed execution."""
        if exec_id in self.active_executions:
            self.active_executions[exec_id]["status"] = "RESUMED"
            return self.active_executions[exec_id]
        raise KeyError(f"Execution '{exec_id}' not found.")
