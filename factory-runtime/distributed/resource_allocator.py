"""
Resource Allocator (v0.15.0)
Cluster resource allocator allocating CPU, RAM, GPU, Tokens, and Provider quota
across worker nodes.
"""

from typing import Dict, Any, List, Optional
from .node_registry import NodeRegistry


class ResourceAllocator:
    """
    Manages multi-node resource allocation and quota tracking.
    """

    def __init__(self, registry: Optional[NodeRegistry] = None):
        self.registry: NodeRegistry = registry or NodeRegistry()
        self.allocated_resources: Dict[str, Dict[str, Any]] = {}

    def allocate(
        self,
        node_id: str,
        cpu_cores: int = 1,
        memory_mb: float = 512.0,
        gpu_count: int = 0,
        token_quota: int = 10000
    ) -> Dict[str, Any]:
        """Allocates cluster resource quota to a specific node."""
        node = self.registry.get_node(node_id)
        if not node:
            return {"status": "FAILED", "reason": f"Node '{node_id}' not found."}

        if node_id not in self.allocated_resources:
            self.allocated_resources[node_id] = {
                "cpu_cores": 0,
                "memory_mb": 0.0,
                "gpu_count": 0,
                "token_quota": 0
            }

        alloc = self.allocated_resources[node_id]
        alloc["cpu_cores"] += cpu_cores
        alloc["memory_mb"] += memory_mb
        alloc["gpu_count"] += gpu_count
        alloc["token_quota"] += token_quota

        return {
            "node_id": node_id,
            "status": "ALLOCATED",
            "allocated": alloc
        }

    def release(self, node_id: str, cpu_cores: int = 1, memory_mb: float = 512.0):
        """Releases resource allocation from a node."""
        if node_id in self.allocated_resources:
            alloc = self.allocated_resources[node_id]
            alloc["cpu_cores"] = max(0, alloc["cpu_cores"] - cpu_cores)
            alloc["memory_mb"] = max(0.0, alloc["memory_mb"] - memory_mb)

    def get_cluster_totals(self) -> Dict[str, Any]:
        """Calculates total cluster capacity and allocated resources."""
        nodes = self.registry.list_nodes()
        total_cpu = sum(n.cpu_cores for n in nodes)
        total_memory = sum(n.memory_mb for n in nodes)
        total_gpu = sum(n.gpu_count for n in nodes)
        return {
            "total_cpu_cores": total_cpu,
            "total_memory_mb": total_memory,
            "total_gpu_count": total_gpu,
            "allocated_nodes_count": len(self.allocated_resources)
        }
