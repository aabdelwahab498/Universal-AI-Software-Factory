"""
Leader Election (v0.15.0)
Consensus-backed leader election algorithm supporting automatic failover, term numbers,
and leader lease renewal.
"""

import time
import uuid
from typing import Dict, Any, Optional
from .node_manager import NodeDescriptor, NodeRole, NodeStatus
from .node_registry import NodeRegistry


class LeaderElection:
    """
    Raft/Bully-inspired leader election protocol for cluster coordination.
    """

    def __init__(self, registry: Optional[NodeRegistry] = None, lease_duration_sec: float = 10.0):
        self.registry: NodeRegistry = registry or NodeRegistry()
        self.lease_duration_sec: float = lease_duration_sec
        self.current_term: int = 1
        self.current_leader_id: Optional[str] = None
        self.lease_expiration: float = 0.0

    def elect_leader(self) -> Optional[NodeDescriptor]:
        """Runs election sequence among active cluster nodes."""
        active_nodes = self.registry.list_active_workers()
        if not active_nodes:
            self.current_leader_id = None
            return None

        # Sort nodes by node_id lexicographically or high capacity for deterministic election
        active_nodes.sort(key=lambda n: n.node_id)
        winner = active_nodes[0]

        # Reset roles
        for node in active_nodes:
            node.role = NodeRole.WORKER

        winner.role = NodeRole.LEADER
        self.current_term += 1
        self.current_leader_id = winner.node_id
        self.lease_expiration = time.time() + self.lease_duration_sec
        return winner

    def renew_lease(self, leader_node_id: str) -> bool:
        """Renews leader lease if caller is current valid leader."""
        if leader_node_id == self.current_leader_id and time.time() < self.lease_expiration:
            self.lease_expiration = time.time() + self.lease_duration_sec
            return True
        return False

    def is_leader_alive(self) -> bool:
        """Checks if current leader lease is valid and active."""
        if not self.current_leader_id:
            return False
        leader = self.registry.get_node(self.current_leader_id)
        if not leader or leader.status != NodeStatus.ACTIVE:
            return False
        return time.time() < self.lease_expiration

    def get_leader_status(self) -> Dict[str, Any]:
        """Returns leader election status."""
        return {
            "current_term": self.current_term,
            "current_leader_id": self.current_leader_id,
            "is_leader_alive": self.is_leader_alive(),
            "lease_expiration": self.lease_expiration
        }
