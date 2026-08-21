"""
Load Balancer (v0.15.0)
Multi-algorithm load balancer supporting Round Robin, Least Loaded, Weighted,
Latency Aware, and Capability Aware node routing.
"""

from enum import Enum
from typing import Dict, Any, List, Optional
from .node_manager import NodeDescriptor, NodeStatus
from .node_registry import NodeRegistry


class BalancingStrategy(str, Enum):
    ROUND_ROBIN = "ROUND_ROBIN"
    LEAST_LOADED = "LEAST_LOADED"
    WEIGHTED = "WEIGHTED"
    LATENCY_AWARE = "LATENCY_AWARE"
    CAPABILITY_AWARE = "CAPABILITY_AWARE"


class LoadBalancer:
    """
    Cluster load balancer selecting optimal target nodes for execution dispatches.
    """

    def __init__(self, registry: Optional[NodeRegistry] = None):
        self.registry: NodeRegistry = registry or NodeRegistry()
        self._rr_index: int = 0
        self.latency_map: Dict[str, float] = {}

    def select_node(
        self,
        strategy: BalancingStrategy = BalancingStrategy.LEAST_LOADED,
        required_capability: Optional[str] = None
    ) -> Optional[NodeDescriptor]:
        """Selects a node using the specified load balancing algorithm."""
        active_nodes = self.registry.list_active_workers()
        if not active_nodes:
            return None

        if required_capability:
            active_nodes = [n for n in active_nodes if required_capability in n.capabilities]
            if not active_nodes:
                return None

        if strategy == BalancingStrategy.ROUND_ROBIN:
            node = active_nodes[self._rr_index % len(active_nodes)]
            self._rr_index += 1
            return node

        elif strategy == BalancingStrategy.LEAST_LOADED:
            active_nodes.sort(key=lambda n: n.load_percentage)
            return active_nodes[0]

        elif strategy == BalancingStrategy.WEIGHTED:
            # Weight proportional to available worker slots
            active_nodes.sort(key=lambda n: (n.max_workers - n.active_workers), reverse=True)
            return active_nodes[0]

        elif strategy == BalancingStrategy.LATENCY_AWARE:
            # Select node with lowest registered latency
            active_nodes.sort(key=lambda n: self.latency_map.get(n.node_id, 10.0))
            return active_nodes[0]

        elif strategy == BalancingStrategy.CAPABILITY_AWARE:
            # Select node with most capabilities match
            active_nodes.sort(key=lambda n: len(n.capabilities), reverse=True)
            return active_nodes[0]

        return active_nodes[0]

    def update_latency(self, node_id: str, latency_ms: float):
        """Updates measured latency entry for a node."""
        self.latency_map[node_id] = latency_ms
