"""
Autoscaler (v0.15.0)
Scales worker nodes and worker thread pools automatically based on CPU, Memory,
Queue length, and Execution latency metrics.
"""

from typing import Dict, Any, List, Optional
from .node_registry import NodeRegistry
from .node_manager import NodeDescriptor, NodeRole, NodeStatus


class Autoscaler:
    """
    Cluster capacity autoscaler adjusting worker nodes pool size dynamically.
    """

    def __init__(
        self,
        registry: Optional[NodeRegistry] = None,
        min_nodes: int = 1,
        max_nodes: int = 100,
        target_cpu_pct: float = 70.0,
        target_queue_length: int = 10
    ):
        self.registry: NodeRegistry = registry or NodeRegistry()
        self.min_nodes: int = min_nodes
        self.max_nodes: int = max_nodes
        self.target_cpu_pct: float = target_cpu_pct
        self.target_queue_length: int = target_queue_length
        self.scale_events_history: List[Dict[str, Any]] = []

    def evaluate_scaling(self, queue_length: int = 0, avg_cpu_pct: float = 50.0) -> Dict[str, Any]:
        """Evaluates metrics and determines whether scale-up or scale-down is required."""
        current_workers = len(self.registry.list_active_workers())
        desired_workers = current_workers

        if (avg_cpu_pct > self.target_cpu_pct or queue_length > self.target_queue_length) and current_workers < self.max_nodes:
            desired_workers = min(self.max_nodes, current_workers + 1)
            action = "SCALE_UP"
        elif avg_cpu_pct < 20.0 and queue_length == 0 and current_workers > self.min_nodes:
            desired_workers = max(self.min_nodes, current_workers - 1)
            action = "SCALE_DOWN"
        else:
            action = "NO_CHANGE"

        result = {
            "current_nodes": current_workers,
            "desired_nodes": desired_workers,
            "action": action,
            "avg_cpu_pct": avg_cpu_pct,
            "queue_length": queue_length
        }
        if action != "NO_CHANGE":
            self.scale_events_history.append(result)

        return result
