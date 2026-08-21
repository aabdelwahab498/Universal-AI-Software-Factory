"""
Tests for Distributed Execution Platform & Cloud Runtime v0.15.0.
Validates node registration, scheduling, leader election, replication,
remote execution, fault detection, recovery, and autoscaling.
"""

import unittest
import tempfile
import shutil
from pathlib import Path
import sys
import time

# Ensure workspace root, factory-runtime, and distributed modules are in sys.path
workspace_dir = Path(__file__).resolve().parent.parent
runtime_dir = workspace_dir / "factory-runtime"
distributed_dir = runtime_dir / "distributed"

for p in [str(workspace_dir), str(runtime_dir), str(distributed_dir)]:
    if p not in sys.path:
        sys.path.insert(0, p)

from control_plane.control_engine import ControlEngine

try:
    from distributed.distributed_engine import DistributedEngine
    from distributed.node_manager import NodeDescriptor, NodeRole, NodeStatus
    from distributed.node_registry import NodeRegistry
    from distributed.cluster_manager import ClusterManager
    from distributed.node_discovery import NodeDiscovery
    from distributed.scheduler import DistributedScheduler, TaskAffinity
    from distributed.load_balancer import LoadBalancer, BalancingStrategy
    from distributed.execution_dispatcher import ExecutionDispatcher
    from distributed.distributed_queue import DistributedQueue
    from distributed.leader_election import LeaderElection
    from distributed.distributed_lock import DistributedLockManager
    from distributed.consensus import ConsensusEngine
    from distributed.autoscaler import Autoscaler
    from distributed.resource_allocator import ResourceAllocator
    from distributed.distributed_cache import DistributedCache
    from distributed.artifact_replication import ArtifactReplication
    from distributed.distributed_storage import DistributedStorage
    from distributed.remote_execution import RemoteExecutor
    from distributed.synchronization_manager import SynchronizationManager
    from distributed.cluster_security import ClusterSecurity
    from distributed.cluster_metrics import ClusterMetrics
    from distributed.cluster_dashboard import ClusterDashboard
except ImportError:
    from distributed_engine import DistributedEngine
    from node_manager import NodeDescriptor, NodeRole, NodeStatus
    from node_registry import NodeRegistry
    from cluster_manager import ClusterManager
    from node_discovery import NodeDiscovery
    from scheduler import DistributedScheduler, TaskAffinity
    from load_balancer import LoadBalancer, BalancingStrategy
    from execution_dispatcher import ExecutionDispatcher
    from distributed_queue import DistributedQueue
    from leader_election import LeaderElection
    from distributed_lock import DistributedLockManager
    from consensus import ConsensusEngine
    from autoscaler import Autoscaler
    from resource_allocator import ResourceAllocator
    from distributed_cache import DistributedCache
    from artifact_replication import ArtifactReplication
    from distributed_storage import DistributedStorage
    from remote_execution import RemoteExecutor
    from synchronization_manager import SynchronizationManager
    from cluster_security import ClusterSecurity
    from cluster_metrics import ClusterMetrics
    from cluster_dashboard import ClusterDashboard


class TestDistributedRuntime(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.temp_workspace = Path(self.temp_dir)
        self.control_engine = ControlEngine(workspace_root=self.temp_workspace)
        self.dist_engine = DistributedEngine(control_engine=self.control_engine)

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    # ------------------------------------------------------------------
    # 1. Distributed Engine & Integration
    # ------------------------------------------------------------------
    def test_distributed_engine_initialization(self):
        self.assertIsNotNone(self.dist_engine.master_descriptor)
        self.assertEqual(self.dist_engine.master_descriptor.role, NodeRole.LEADER)
        status = self.dist_engine.get_cluster_status()
        self.assertIn("cluster_overview", status)
        self.assertTrue(status["cluster_overview"]["is_active"])

    # ------------------------------------------------------------------
    # 2. Node Registration & Discovery
    # ------------------------------------------------------------------
    def test_node_discovery_and_registration(self):
        node = self.dist_engine.register_worker_node(
            node_id="worker-node-01",
            hostname="worker-host-01",
            capabilities=["code_gen", "test_runner"]
        )
        self.assertEqual(node.node_id, "worker-node-01")
        self.assertEqual(node.role, NodeRole.WORKER)
        self.assertIn("code_gen", node.capabilities)

        nodes = self.dist_engine.registry.list_nodes()
        self.assertEqual(len(nodes), 2)  # Leader + 1 Worker

    # ------------------------------------------------------------------
    # 3. Distributed Scheduler & Load Balancer
    # ------------------------------------------------------------------
    def test_scheduling_and_load_balancing(self):
        self.dist_engine.register_worker_node("worker-node-01", capabilities=["ai_model"])
        self.dist_engine.register_worker_node("worker-node-02", capabilities=["data_pipeline"])

        # Schedule task with affinity requirement
        affinity = TaskAffinity(required_capabilities=["ai_model"])
        chosen_node = self.dist_engine.scheduler.schedule_task("task_01", affinity=affinity)
        self.assertIsNotNone(chosen_node)
        self.assertEqual(chosen_node.node_id, "worker-node-01")

        # Load balancer round robin
        lb_node = self.dist_engine.load_balancer.select_node(strategy=BalancingStrategy.ROUND_ROBIN)
        self.assertIsNotNone(lb_node)

    # ------------------------------------------------------------------
    # 4. Remote Execution & Task Dispatching
    # ------------------------------------------------------------------
    def test_remote_execution_and_dispatching(self):
        self.dist_engine.register_worker_node("worker-node-01")
        res = self.dist_engine.dispatch_remote_task(
            task_name="generate_backend",
            payload={"stack": "fastapi"}
        )
        self.assertEqual(res["status"], "COMPLETED")
        self.assertIn("task_id", res)

    # ------------------------------------------------------------------
    # 5. Leader Election & Failover
    # ------------------------------------------------------------------
    def test_leader_election_and_failover(self):
        le = self.dist_engine.leader_election
        self.assertTrue(le.is_leader_alive())
        self.assertEqual(le.current_leader_id, self.dist_engine.master_descriptor.node_id)

        # Force leader failure
        self.dist_engine.master_descriptor.status = NodeStatus.OFFLINE
        new_leader = le.elect_leader()
        self.assertIsNone(new_leader)  # No active workers available to elect

    # ------------------------------------------------------------------
    # 6. Distributed Locks & Consensus
    # ------------------------------------------------------------------
    def test_distributed_locks_and_consensus(self):
        lm = self.dist_engine.lock_manager
        token1 = lm.acquire_lock("resource_key", "node-01", ttl_sec=5.0)
        self.assertIsNotNone(token1)

        token2 = lm.acquire_lock("resource_key", "node-02", ttl_sec=5.0)
        self.assertIsNone(token2)  # Mutual exclusion held

        self.assertTrue(lm.release_lock("resource_key", token1))

        # Consensus proposal
        prop = self.dist_engine.consensus.propose_agreement("CONFIG", {"setting": "scale_workers"})
        self.assertTrue(prop["approved"])

    # ------------------------------------------------------------------
    # 7. Replication & Storage
    # ------------------------------------------------------------------
    def test_state_and_artifact_replication(self):
        self.dist_engine.register_worker_node("worker-01")
        self.dist_engine.register_worker_node("worker-02")

        rep_result = self.dist_engine.artifact_replication.replicate_artifact(
            artifact_id="ART-101",
            artifact_type="code_spec",
            content="print('hello')",
            target_nodes=["worker-01", "worker-02"]
        )
        self.assertEqual(rep_result["status"], "REPLICATED")

        # Distributed Storage
        st = self.dist_engine.storage.store_object("artifacts", "key_1", {"data": 123})
        self.assertEqual(st["status"], "STORED")
        self.assertEqual(self.dist_engine.storage.fetch_object("artifacts", "key_1")["data"], 123)

    # ------------------------------------------------------------------
    # 8. Autoscaling & Metrics
    # ------------------------------------------------------------------
    def test_autoscaling_and_metrics(self):
        autoscaler = self.dist_engine.autoscaler
        res = autoscaler.evaluate_scaling(queue_length=25, avg_cpu_pct=85.0)
        self.assertEqual(res["action"], "SCALE_UP")

        metrics = self.dist_engine.metrics.collect_cluster_metrics()
        self.assertIn("active_nodes_count", metrics)
        self.assertIn("cluster_utilization_pct", metrics)

    # ------------------------------------------------------------------
    # 9. Cluster Security & mTLS
    # ------------------------------------------------------------------
    def test_cluster_security(self):
        sec = self.dist_engine.security
        cert = sec.issue_node_certificate("worker-node-99")
        self.assertTrue(cert["valid"])
        self.assertTrue(sec.validate_node_action("worker-node-99", action="execute"))


if __name__ == "__main__":
    unittest.main()
