"""
Worker Node (v0.15.0)
Remotely executable worker node runtime supporting remote task execution,
artifact upload, log streaming, heartbeat emission, and health reports.
"""

import time
import uuid
from typing import Dict, Any, List, Optional, Callable
from .node_manager import NodeDescriptor, NodeRole, NodeStatus


class WorkerNode:
    """
    Executable runtime instance of a worker node in the cluster.
    """

    def __init__(self, descriptor: NodeDescriptor):
        self.descriptor: NodeDescriptor = descriptor
        self.active_tasks: Dict[str, Dict[str, Any]] = {}
        self.uploaded_artifacts: Dict[str, bytes] = {}
        self.log_buffers: Dict[str, List[str]] = {}

    def execute_task(self, task_id: str, task_name: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Executes a task remotely on this worker node."""
        if self.descriptor.active_workers >= self.descriptor.max_workers:
            return {"task_id": task_id, "status": "DENIED", "reason": "Worker node capacity exhausted."}

        self.descriptor.active_workers += 1
        start_time = time.time()

        task_record = {
            "task_id": task_id,
            "task_name": task_name,
            "payload": payload,
            "node_id": self.descriptor.node_id,
            "status": "RUNNING",
            "start_time": start_time
        }
        self.active_tasks[task_id] = task_record
        self.log_buffers[task_id] = [f"Task {task_id} [{task_name}] started on node {self.descriptor.node_id}."]

        # Simulate execution completion
        task_record["status"] = "COMPLETED"
        task_record["end_time"] = time.time()
        task_record["result"] = {"output": f"Task {task_name} executed successfully on {self.descriptor.node_id}."}
        
        self.descriptor.active_workers = max(0, self.descriptor.active_workers - 1)
        return task_record

    def upload_artifact(self, artifact_name: str, content: bytes) -> Dict[str, Any]:
        """Uploads an artifact to the worker node storage."""
        self.uploaded_artifacts[artifact_name] = content
        return {
            "artifact_name": artifact_name,
            "size_bytes": len(content),
            "node_id": self.descriptor.node_id,
            "status": "UPLOADED"
        }

    def get_log_stream(self, task_id: str) -> List[str]:
        """Gets log stream for a running or completed task."""
        return self.log_buffers.get(task_id, [])

    def emit_heartbeat(self) -> Dict[str, Any]:
        """Emits heartbeat status update."""
        self.descriptor.last_heartbeat = time.time()
        return {
            "node_id": self.descriptor.node_id,
            "status": self.descriptor.status.value,
            "active_workers": self.descriptor.active_workers,
            "timestamp": self.descriptor.last_heartbeat
        }

    def get_health_report(self) -> Dict[str, Any]:
        """Returns node health metrics report."""
        return {
            "node_id": self.descriptor.node_id,
            "healthy": self.descriptor.status == NodeStatus.ACTIVE,
            "active_workers": self.descriptor.active_workers,
            "max_workers": self.descriptor.max_workers,
            "load_pct": self.descriptor.load_percentage,
            "artifacts_count": len(self.uploaded_artifacts),
            "cpu_cores": self.descriptor.cpu_cores,
            "memory_mb": self.descriptor.memory_mb
        }
