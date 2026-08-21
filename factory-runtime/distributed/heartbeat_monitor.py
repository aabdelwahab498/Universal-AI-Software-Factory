"""
Heartbeat Monitor (v0.15.0)
Background monitor tracking node heartbeats, updating health status, and identifying timed-out nodes.
"""

import time
from typing import Dict, Any, List, Optional
from .node_registry import NodeRegistry
from .node_manager import NodeStatus


class HeartbeatMonitor:
    """
    Heartbeat monitor verifying node freshness.
    """

    def __init__(self, registry: Optional[NodeRegistry] = None, timeout_sec: float = 15.0):
        self.registry: NodeRegistry = registry or NodeRegistry()
        self.timeout_sec: float = timeout_sec

    def record_heartbeat(self, node_id: str) -> bool:
        """Records a heartbeat timestamp for a node."""
        node = self.registry.get_node(node_id)
        if node:
            node.last_heartbeat = time.time()
            if node.status == NodeStatus.DEGRADED or node.status == NodeStatus.OFFLINE:
                node.status = NodeStatus.ACTIVE
            return True
        return False

    def evaluate_heartbeats(self) -> List[Dict[str, Any]]:
        """Evaluates node heartbeats against timeout threshold."""
        now = time.time()
        stale_nodes = []

        for node in self.registry.list_nodes():
            elapsed = now - node.last_heartbeat
            if elapsed > self.timeout_sec:
                node.status = NodeStatus.OFFLINE
                stale_nodes.append({"node_id": node.node_id, "status": "OFFLINE", "elapsed_sec": elapsed})
            elif elapsed > (self.timeout_sec / 2):
                node.status = NodeStatus.DEGRADED
                stale_nodes.append({"node_id": node.node_id, "status": "DEGRADED", "elapsed_sec": elapsed})

        return stale_nodes
