"""
Node Discovery (v0.15.0)
Automatic node discovery, heartbeat polling, role mapping, version verification,
and node health tracking across the cluster.
"""

import time
from typing import Dict, Any, List, Optional
from .node_manager import NodeDescriptor, NodeRole, NodeStatus
from .node_registry import NodeRegistry


class NodeDiscovery:
    """
    Discovers new cluster nodes and periodically checks node heartbeats.
    """

    def __init__(self, registry: Optional[NodeRegistry] = None, heartbeat_timeout_sec: float = 30.0):
        self.registry: NodeRegistry = registry or NodeRegistry()
        self.heartbeat_timeout_sec: float = heartbeat_timeout_sec

    def discover_node(
        self,
        node_id: str,
        hostname: str,
        ip_address: str,
        port: int = 9090,
        role: NodeRole = NodeRole.WORKER,
        capabilities: Optional[List[str]] = None,
        max_workers: int = 8,
        tags: Optional[Dict[str, str]] = None
    ) -> NodeDescriptor:
        """Registers a newly discovered cluster node into the registry."""
        desc = NodeDescriptor(
            node_id=node_id,
            hostname=hostname,
            ip_address=ip_address,
            port=port,
            role=role,
            status=NodeStatus.ACTIVE,
            capabilities=capabilities or ["general_execution"],
            max_workers=max_workers,
            tags=tags or {},
            last_heartbeat=time.time()
        )
        self.registry.register_node(desc)
        return desc

    def scan_unhealthy_nodes(self) -> List[NodeDescriptor]:
        """Scans for nodes with stale heartbeats and marks them DEGRADED or OFFLINE."""
        now = time.time()
        unhealthy = []
        for node in self.registry.list_nodes():
            if now - node.last_heartbeat > self.heartbeat_timeout_sec:
                node.status = NodeStatus.OFFLINE
                unhealthy.append(node)
            elif now - node.last_heartbeat > (self.heartbeat_timeout_sec / 2):
                node.status = NodeStatus.DEGRADED
                unhealthy.append(node)
        return unhealthy
