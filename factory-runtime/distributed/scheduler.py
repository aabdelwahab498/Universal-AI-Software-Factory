"""
Distributed Scheduler (v0.15.0)
Resource-aware distributed DAG stage scheduler supporting node affinity, anti-affinity,
task priority, and capacity matching.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from .node_manager import NodeDescriptor, NodeRole, NodeStatus
from .node_registry import NodeRegistry


@dataclass
class TaskAffinity:
    required_capabilities: List[str] = field(default_factory=list)
    preferred_node_ids: List[str] = field(default_factory=list)
    anti_affinity_node_ids: List[str] = field(default_factory=list)
    required_tags: Dict[str, str] = field(default_factory=dict)


class DistributedScheduler:
    """
    DAG task scheduler matching task requirements against available cluster worker nodes.
    """

    def __init__(self, registry: Optional[NodeRegistry] = None):
        self.registry: NodeRegistry = registry or NodeRegistry()

    def schedule_task(
        self,
        task_id: str,
        affinity: Optional[TaskAffinity] = None,
        priority: int = 5,
        required_cpu: int = 1,
        required_memory_mb: float = 512.0
    ) -> Optional[NodeDescriptor]:
        """
        Schedules a task to the best candidate node in the cluster based on affinity and capacity.
        """
        active_nodes = self.registry.list_nodes(status=NodeStatus.ACTIVE)
        if not active_nodes:
            return None

        candidates = []
        affinity = affinity or TaskAffinity()

        for node in active_nodes:
            # Skip anti-affinity nodes
            if node.node_id in affinity.anti_affinity_node_ids:
                continue

            # Check capacity
            if node.active_workers >= node.max_workers:
                continue
            if node.cpu_cores < required_cpu or node.memory_mb < required_memory_mb:
                continue

            # Check capabilities
            if any(cap not in node.capabilities for cap in affinity.required_capabilities):
                continue

            # Check required tags
            if any(node.tags.get(k) != v for k, v in affinity.required_tags.items()):
                continue

            # Score candidate node
            score = 100.0 - node.load_percentage
            if node.node_id in affinity.preferred_node_ids:
                score += 50.0

            candidates.append((score, node))

        if not candidates:
            return None

        # Pick node with highest suitability score
        candidates.sort(key=lambda x: x[0], reverse=True)
        chosen_node = candidates[0][1]
        chosen_node.active_workers += 1
        return chosen_node
