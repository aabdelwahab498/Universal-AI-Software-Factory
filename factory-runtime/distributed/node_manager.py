"""
Node Manager (v0.15.0)
Manages cluster node descriptors, roles, capabilities, and capacity tracking.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional, Set
import time


class NodeRole(str, Enum):
    LEADER = "LEADER"
    WORKER = "WORKER"
    STANDBY = "STANDBY"
    GATEWAY = "GATEWAY"


class NodeStatus(str, Enum):
    ACTIVE = "ACTIVE"
    DRAINING = "DRAINING"
    MAINTENANCE = "MAINTENANCE"
    OFFLINE = "OFFLINE"
    DEGRADED = "DEGRADED"


@dataclass
class NodeDescriptor:
    node_id: str
    hostname: str
    ip_address: str
    port: int = 9090
    role: NodeRole = NodeRole.WORKER
    status: NodeStatus = NodeStatus.ACTIVE
    capabilities: List[str] = field(default_factory=list)
    cpu_cores: int = 8
    memory_mb: float = 16384.0
    gpu_count: int = 0
    max_workers: int = 8
    active_workers: int = 0
    tags: Dict[str, str] = field(default_factory=dict)
    last_heartbeat: float = field(default_factory=time.time)
    version: str = "0.15.0"

    @property
    def load_percentage(self) -> float:
        if self.max_workers == 0:
            return 100.0
        return (self.active_workers / self.max_workers) * 100.0


class NodeManager:
    """
    Manages lifecycle and capacity state for a single cluster node entry.
    """

    def __init__(self, descriptor: NodeDescriptor):
        self.descriptor: NodeDescriptor = descriptor

    def update_status(self, new_status: NodeStatus) -> NodeStatus:
        self.descriptor.status = new_status
        return self.descriptor.status

    def heartbeat(self):
        self.descriptor.last_heartbeat = time.time()

    def allocate_worker(self) -> bool:
        if self.descriptor.active_workers < self.descriptor.max_workers and self.descriptor.status == NodeStatus.ACTIVE:
            self.descriptor.active_workers += 1
            return True
        return False

    def release_worker(self):
        if self.descriptor.active_workers > 0:
            self.descriptor.active_workers -= 1

    def to_dict(self) -> Dict[str, Any]:
        return {
            "node_id": self.descriptor.node_id,
            "hostname": self.descriptor.hostname,
            "ip_address": self.descriptor.ip_address,
            "port": self.descriptor.port,
            "role": self.descriptor.role.value,
            "status": self.descriptor.status.value,
            "capabilities": self.descriptor.capabilities,
            "cpu_cores": self.descriptor.cpu_cores,
            "memory_mb": self.descriptor.memory_mb,
            "gpu_count": self.descriptor.gpu_count,
            "max_workers": self.descriptor.max_workers,
            "active_workers": self.descriptor.active_workers,
            "load_pct": self.descriptor.load_percentage,
            "tags": self.descriptor.tags,
            "last_heartbeat": self.descriptor.last_heartbeat,
            "version": self.descriptor.version
        }
