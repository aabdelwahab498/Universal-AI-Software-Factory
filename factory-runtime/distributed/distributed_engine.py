"""
Distributed Engine (v0.15.0)
Master Engine Facade & Coordinator for the Distributed Execution Platform & Cloud Runtime v0.15.0.
Coordinates all cluster operations, exposes a unified interface, and integrates exclusively
through the Control Plane (ControlEngine v0.13.0).
"""

from pathlib import Path
from typing import Dict, Any, List, Optional
import time
import sys

# Ensure control plane imports can be resolved
runtime_dir = Path(__file__).resolve().parent.parent
if str(runtime_dir) not in sys.path:
    sys.path.insert(0, str(runtime_dir))

try:
    from control_plane.control_engine import ControlEngine
except ImportError:
    from factory_runtime.control_plane.control_engine import ControlEngine

from .node_manager import NodeDescriptor, NodeRole, NodeStatus
from .node_registry import NodeRegistry
from .node_discovery import NodeDiscovery
from .cluster_manager import ClusterManager
from .scheduler import DistributedScheduler, TaskAffinity
from .load_balancer import LoadBalancer, BalancingStrategy
from .execution_dispatcher import ExecutionDispatcher
from .distributed_queue import DistributedQueue
from .message_transport import MessageTransport
from .service_mesh import ServiceMesh
from .replication_manager import ReplicationManager
from .heartbeat_monitor import HeartbeatMonitor
from .fault_detector import FaultDetector
from .leader_election import LeaderElection
from .distributed_lock import DistributedLockManager
from .consensus import ConsensusEngine
from .autoscaler import Autoscaler
from .resource_allocator import ResourceAllocator
from .distributed_cache import DistributedCache
from .artifact_replication import ArtifactReplication
from .distributed_storage import DistributedStorage
from .remote_execution import RemoteExecutor
from .synchronization_manager import SynchronizationManager
from .cluster_security import ClusterSecurity
from .cluster_metrics import ClusterMetrics
from .cluster_dashboard import ClusterDashboard


class DistributedEngine:
    """
    Master Coordinator for the Distributed Execution Platform & Cloud Runtime v0.15.0.
    Unifies multi-node scheduling, cluster management, remote execution, leader election,
    state replication, and cloud-native scaling under a single facade.
    Integrates via ControlEngine.
    """

    def __init__(
        self,
        control_engine: Optional[ControlEngine] = None,
        master_node_id: str = "master-node-01",
        hostname: str = "localhost"
    ):
        self.control_engine: ControlEngine = control_engine or ControlEngine()
        
        # Self node descriptor
        self.master_descriptor = NodeDescriptor(
            node_id=master_node_id,
            hostname=hostname,
            ip_address="127.0.0.1",
            role=NodeRole.LEADER,
            status=NodeStatus.ACTIVE,
            capabilities=["master_control", "scheduling", "consensus", "execution"]
        )

        # Core Cluster Components
        self.registry = NodeRegistry()
        self.cluster_manager = ClusterManager(cluster_name="factory-cloud-cluster", registry=self.registry)
        self.cluster_manager.create_cluster(self.master_descriptor)

        self.node_discovery = NodeDiscovery(registry=self.registry)
        self.scheduler = DistributedScheduler(registry=self.registry)
        self.load_balancer = LoadBalancer(registry=self.registry)
        self.dispatcher = ExecutionDispatcher(load_balancer=self.load_balancer)
        self.queue = DistributedQueue()
        self.transport = MessageTransport()
        self.service_mesh = ServiceMesh(mtls_enabled=True)
        self.replication = ReplicationManager()
        self.heartbeat = HeartbeatMonitor(registry=self.registry)
        self.fault_detector = FaultDetector(heartbeat_monitor=self.heartbeat, registry=self.registry)
        self.leader_election = LeaderElection(registry=self.registry)
        self.leader_election.elect_leader()
        self.lock_manager = DistributedLockManager()
        self.consensus = ConsensusEngine(registry=self.registry)
        self.autoscaler = Autoscaler(registry=self.registry)
        self.resource_allocator = ResourceAllocator(registry=self.registry)
        self.cache = DistributedCache()
        self.artifact_replication = ArtifactReplication(replication_manager=self.replication)
        self.storage = DistributedStorage()
        self.remote_executor = RemoteExecutor()
        self.sync_manager = SynchronizationManager()
        self.security = ClusterSecurity()
        self.metrics = ClusterMetrics(registry=self.registry)
        self.dashboard = ClusterDashboard(
            cluster_manager=self.cluster_manager,
            registry=self.registry,
            metrics=self.metrics
        )

        # Register DistributedEngine with ControlEngine
        try:
            self.control_engine.runtime_manager.register_engine(
                engine_name="DistributedEngine",
                instance=self,
                version="0.15.0",
                capabilities=["distributed_execution", "multi_node_orchestration", "auto_scaling", "leader_election"]
            )
        except Exception:
            pass

    def register_worker_node(
        self,
        node_id: str,
        hostname: str = "worker-host",
        ip_address: str = "127.0.0.1",
        capabilities: Optional[List[str]] = None,
        max_workers: int = 8
    ) -> NodeDescriptor:
        """Discovers and joins a remote worker node to the cluster."""
        node = self.node_discovery.discover_node(
            node_id=node_id,
            hostname=hostname,
            ip_address=ip_address,
            role=NodeRole.WORKER,
            capabilities=capabilities or ["general_execution"],
            max_workers=max_workers
        )
        self.security.issue_node_certificate(node_id)
        return node

    def dispatch_remote_task(
        self,
        task_name: str,
        payload: Dict[str, Any],
        required_capability: Optional[str] = None
    ) -> Dict[str, Any]:
        """Dispatches a task for distributed execution on an optimal worker node."""
        return self.dispatcher.dispatch_task(
            task_name=task_name,
            payload=payload,
            required_capability=required_capability
        )

    def get_cluster_status(self) -> Dict[str, Any]:
        """Returns unified cluster dashboard telemetry overview."""
        return self.dashboard.get_dashboard_overview()

    def boot_cluster(self) -> bool:
        """Boots the distributed cluster subsystems."""
        return self.control_engine.boot()

    def shutdown_cluster(self) -> bool:
        """Shuts down the distributed cluster."""
        self.cluster_manager.shutdown_cluster()
        return True
