"""
Node Registry (v0.15.0)
Thread-safe cluster node registry tracking active, draining, offline, and maintenance nodes.
"""

import threading
from typing import Dict, Any, List, Optional
from .node_manager import NodeDescriptor, NodeRole, NodeStatus


class NodeRegistry:
    """
    Central node registry for node metadata and capacity tracking across the cluster.
    """

    def __init__(self):
        self._lock = threading.Lock()
        self._nodes: Dict[str, NodeDescriptor] = {}

    def register_node(self, descriptor: NodeDescriptor) -> NodeDescriptor:
        with self._lock:
            self._nodes[descriptor.node_id] = descriptor
            return descriptor

    def unregister_node(self, node_id: str) -> bool:
        with self._lock:
            if node_id in self._nodes:
                del self._nodes[node_id]
                return True
            return False

    def get_node(self, node_id: str) -> Optional[NodeDescriptor]:
        with self._lock:
            return self._nodes.get(node_id)

    def list_nodes(self, role: Optional[NodeRole] = None, status: Optional[NodeStatus] = None) -> List[NodeDescriptor]:
        with self._lock:
            nodes = list(self._nodes.values())
            if role:
                nodes = [n for n in nodes if n.role == role]
            if status:
                nodes = [n for n in nodes if n.status == status]
            return nodes

    def list_active_workers(self) -> List[NodeDescriptor]:
        return self.list_nodes(status=NodeStatus.ACTIVE)

    def get_leader_node(self) -> Optional[NodeDescriptor]:
        leaders = self.list_nodes(role=NodeRole.LEADER, status=NodeStatus.ACTIVE)
        return leaders[0] if leaders else None

    def update_node_status(self, node_id: str, new_status: NodeStatus) -> bool:
        with self._lock:
            if node_id in self._nodes:
                self._nodes[node_id].status = new_status
                return True
            return False
