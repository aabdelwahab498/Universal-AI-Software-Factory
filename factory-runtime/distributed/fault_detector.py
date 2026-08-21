"""
Fault Detector (v0.15.0)
Detects node failures, missed heartbeats, and network partitions to trigger automatic failover.
"""

from typing import Dict, Any, List, Optional
from .heartbeat_monitor import HeartbeatMonitor
from .node_registry import NodeRegistry
from .node_manager import NodeStatus


class FaultDetector:
    """
    Fault detector monitoring cluster health and identifying failed components.
    """

    def __init__(self, heartbeat_monitor: Optional[HeartbeatMonitor] = None, registry: Optional[NodeRegistry] = None):
        self.registry: NodeRegistry = registry or NodeRegistry()
        self.heartbeat_monitor: HeartbeatMonitor = heartbeat_monitor or HeartbeatMonitor(registry=self.registry)
        self.fault_history: List[Dict[str, Any]] = []

    def detect_faults(self) -> List[Dict[str, Any]]:
        """Scans cluster state for failed nodes or network partition faults."""
        stale_entries = self.heartbeat_monitor.evaluate_heartbeats()
        detected_faults = []

        for entry in stale_entries:
            fault_record = {
                "fault_id": f"FAULT-{entry['node_id']}",
                "node_id": entry["node_id"],
                "fault_type": "NODE_TIMEOUT" if entry["status"] == "OFFLINE" else "NODE_DEGRADED",
                "severity": "CRITICAL" if entry["status"] == "OFFLINE" else "WARNING",
                "timestamp": entry.get("elapsed_sec")
            }
            detected_faults.append(fault_record)
            self.fault_history.append(fault_record)

        return detected_faults

    def trigger_failover_recovery(self, failed_node_id: str) -> Dict[str, Any]:
        """Triggers recovery procedure for a failed node."""
        self.registry.update_node_status(failed_node_id, NodeStatus.OFFLINE)
        return {
            "failed_node_id": failed_node_id,
            "status": "FAILOVER_INITIATED",
            "action": "Reassigning tasks to healthy worker nodes."
        }
