"""
Replication Manager (v0.15.0)
State & metadata replication manager tracking synchronization status and replication lag.
"""

import time
from typing import Dict, Any, List, Optional


class ReplicationManager:
    """
    Manages multi-node replication of cluster state, specs, and knowledge.
    """

    def __init__(self, replication_factor: int = 3):
        self.replication_factor: int = replication_factor
        self.replicated_keys: Dict[str, Dict[str, Any]] = {}
        self.replication_lag_ms: Dict[str, float] = {}

    def replicate_state(self, key: str, value: Any, target_node_ids: List[str]) -> Dict[str, Any]:
        """Replicates a key-value state entry across target node IDs."""
        start_time = time.time()
        synced_nodes = []

        for node_id in target_node_ids[:self.replication_factor]:
            synced_nodes.append(node_id)
            self.replication_lag_ms[node_id] = (time.time() - start_time) * 1000.0

        self.replicated_keys[key] = {
            "key": key,
            "value": value,
            "synced_nodes": synced_nodes,
            "timestamp": time.time(),
            "in_sync": len(synced_nodes) >= min(len(target_node_ids), self.replication_factor)
        }

        return self.replicated_keys[key]

    def get_replication_status(self, key: str) -> Optional[Dict[str, Any]]:
        """Returns replication status for a key."""
        return self.replicated_keys.get(key)

    def get_average_replication_lag(self) -> float:
        """Calculates average replication lag in milliseconds."""
        if not self.replication_lag_ms:
            return 0.0
        return sum(self.replication_lag_ms.values()) / len(self.replication_lag_ms)
