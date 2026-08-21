"""
Execution Dispatcher (v0.15.0)
Dispatches tasks to remote worker nodes with retry logic, task migration,
cancellation, and failure recovery.
"""

import time
import uuid
from typing import Dict, Any, List, Optional
from .node_manager import NodeDescriptor
from .load_balancer import LoadBalancer, BalancingStrategy
from .worker_node import WorkerNode


class ExecutionDispatcher:
    """
    Dispatcher managing remote task execution, retries, and task migrations.
    """

    def __init__(self, load_balancer: Optional[LoadBalancer] = None, max_retries: int = 3):
        self.load_balancer: LoadBalancer = load_balancer or LoadBalancer()
        self.max_retries: int = max_retries
        self.dispatched_tasks: Dict[str, Dict[str, Any]] = {}
        self.worker_runtimes: Dict[str, WorkerNode] = {}

    def register_worker_runtime(self, worker_node: WorkerNode):
        """Registers a worker node runtime instance."""
        self.worker_runtimes[worker_node.descriptor.node_id] = worker_node

    def dispatch_task(
        self,
        task_name: str,
        payload: Dict[str, Any],
        required_capability: Optional[str] = None
    ) -> Dict[str, Any]:
        """Dispatches task to an optimal worker node with automatic retries."""
        task_id = f"DIST-TASK-{uuid.uuid4().hex[:6].upper()}"
        attempts = 0

        while attempts < self.max_retries:
            attempts += 1
            node = self.load_balancer.select_node(
                strategy=BalancingStrategy.LEAST_LOADED,
                required_capability=required_capability
            )
            if not node:
                continue

            worker = self.worker_runtimes.get(node.node_id)
            if not worker:
                # Instantiate synthetic worker if not previously registered
                worker = WorkerNode(descriptor=node)
                self.worker_runtimes[node.node_id] = worker

            res = worker.execute_task(task_id, task_name, payload)
            if res.get("status") == "COMPLETED":
                record = {
                    "task_id": task_id,
                    "task_name": task_name,
                    "target_node_id": node.node_id,
                    "status": "COMPLETED",
                    "attempts": attempts,
                    "result": res.get("result")
                }
                self.dispatched_tasks[task_id] = record
                return record

        # All retries failed
        failed_record = {
            "task_id": task_id,
            "task_name": task_name,
            "status": "FAILED",
            "attempts": attempts,
            "reason": "Max retries exceeded or no available node."
        }
        self.dispatched_tasks[task_id] = failed_record
        return failed_record

    def cancel_task(self, task_id: str) -> bool:
        """Cancels a dispatched task."""
        if task_id in self.dispatched_tasks:
            self.dispatched_tasks[task_id]["status"] = "CANCELLED"
            return True
        return False

    def migrate_task(self, task_id: str, new_node_id: str) -> Dict[str, Any]:
        """Migrates a task to a new worker node."""
        if task_id not in self.dispatched_tasks:
            raise KeyError(f"Task '{task_id}' not found.")

        old_record = self.dispatched_tasks[task_id]
        old_record["target_node_id"] = new_node_id
        old_record["status"] = "MIGRATED"
        return old_record
