"""
Cluster Manager (v0.15.0)
Orchestrates cluster creation, node join/leave operations, maintenance mode,
node draining, rolling restarts, and graceful cluster shutdown.
"""

from typing import Dict, Any, List, Optional
import time

from .node_manager import NodeDescriptor, NodeRole, NodeStatus
from .node_registry import NodeRegistry


class ClusterManager:
    """
    Master cluster management coordinator.
    """

    def __init__(self, cluster_name: str = "factory-cluster-01", registry: Optional[NodeRegistry] = None):
        self.cluster_name: str = cluster_name
        self.registry: NodeRegistry = registry or NodeRegistry()
        self.is_active: bool = False
        self.created_at: float = time.time()

    def create_cluster(self, leader_descriptor: NodeDescriptor) -> Dict[str, Any]:
        """Initializes a new cluster with an initial leader node."""
        leader_descriptor.role = NodeRole.LEADER
        leader_descriptor.status = NodeStatus.ACTIVE
        self.registry.register_node(leader_descriptor)
        self.is_active = True

        return {
            "cluster_name": self.cluster_name,
            "status": "INITIALIZED",
            "leader_node_id": leader_descriptor.node_id,
            "nodes_count": len(self.registry.list_nodes())
        }

    def join_node(self, descriptor: NodeDescriptor) -> bool:
        """Adds a worker or standby node to the active cluster."""
        if not self.is_active:
            raise RuntimeError("Cluster is not initialized.")
        descriptor.status = NodeStatus.ACTIVE
        self.registry.register_node(descriptor)
        return True

    def leave_node(self, node_id: str) -> bool:
        """Removes a node from the cluster."""
        return self.registry.unregister_node(node_id)

    def set_maintenance_mode(self, node_id: str, enabled: bool) -> bool:
        """Toggles maintenance mode for a specific node."""
        new_status = NodeStatus.MAINTENANCE if enabled else NodeStatus.ACTIVE
        return self.registry.update_node_status(node_id, new_status)

    def drain_node(self, node_id: str) -> Dict[str, Any]:
        """Sets node status to DRAINING to complete in-flight tasks without accepting new work."""
        success = self.registry.update_node_status(node_id, NodeStatus.DRAINING)
        node = self.registry.get_node(node_id)
        return {
            "node_id": node_id,
            "status": "DRAINING" if success else "FAILED",
            "active_workers": node.active_workers if node else 0
        }

    def rolling_restart(self) -> List[Dict[str, Any]]:
        """Executes sequential rolling restarts across all worker nodes."""
        results = []
        for node in self.registry.list_nodes(role=NodeRole.WORKER):
            self.drain_node(node.node_id)
            node.status = NodeStatus.MAINTENANCE
            # Simulate restart
            node.status = NodeStatus.ACTIVE
            results.append({"node_id": node.node_id, "status": "RESTARTED"})
        return results

    def shutdown_cluster(self) -> bool:
        """Shuts down all nodes and deactivates cluster."""
        for node in self.registry.list_nodes():
            node.status = NodeStatus.OFFLINE
        self.is_active = False
        return True

    def get_cluster_overview(self) -> Dict[str, Any]:
        """Returns comprehensive cluster overview state."""
        nodes = self.registry.list_nodes()
        leader = self.registry.get_leader_node()
        return {
            "cluster_name": self.cluster_name,
            "is_active": self.is_active,
            "leader": leader.node_id if leader else None,
            "total_nodes": len(nodes),
            "active_nodes": len([n for n in nodes if n.status == NodeStatus.ACTIVE]),
            "workers_count": len([n for n in nodes if n.role == NodeRole.WORKER]),
            "uptime_sec": time.time() - self.created_at
        }
