import sys
import unittest
import tempfile
import shutil
from pathlib import Path

# Add workspace root and factory-runtime to path
workspace_dir = Path(__file__).resolve().parent.parent
runtime_dir = workspace_dir / "factory-runtime"

if str(runtime_dir) not in sys.path:
    sys.path.insert(0, str(runtime_dir))
if str(workspace_dir) not in sys.path:
    sys.path.insert(0, str(workspace_dir))

from events.event_bus import EventBus
from security.permission_engine import PermissionAction

from control_plane.system_state import SystemState, SystemStateMachine
from control_plane.service_registry import ServiceRegistry
from control_plane.dependency_graph import DependencyGraphManager
from control_plane.health_manager import HealthManager
from control_plane.lifecycle_controller import LifecycleController
from control_plane.configuration_manager import ConfigurationManager
from control_plane.environment_manager import EnvironmentManager, EnvironmentType
from control_plane.feature_flag_manager import FeatureFlagManager
from control_plane.resource_manager import ResourceManager
from control_plane.task_governor import TaskGovernor
from control_plane.policy_orchestrator import PolicyOrchestrator
from control_plane.event_coordinator import EventCoordinator
from control_plane.dashboard_api import DashboardAPI
from control_plane.runtime_manager import RuntimeManager
from control_plane.factory_controller import FactoryController
from control_plane.control_engine import ControlEngine

class TestControlPlane(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.temp_workspace = Path(self.temp_dir)

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_system_state_initial_state(self):
        sm = SystemStateMachine()
        self.assertEqual(sm.current_state, SystemState.INITIALIZING)

    def test_system_state_valid_transitions(self):
        sm = SystemStateMachine()
        sm.transition_to(SystemState.READY)
        self.assertEqual(sm.current_state, SystemState.READY)

        sm.transition_to(SystemState.RUNNING)
        self.assertEqual(sm.current_state, SystemState.RUNNING)

    def test_system_state_invalid_transition(self):
        sm = SystemStateMachine()
        with self.assertRaises(ValueError):
            sm.transition_to(SystemState.UPGRADING)  # Cannot go INITIALIZING -> UPGRADING directly

    def test_service_registry_registration(self):
        sr = ServiceRegistry()
        rec = sr.register_service("knowledge_engine", "0.8.0", capabilities=["semantic_search", "memory"])
        self.assertEqual(rec.service_id, "knowledge_engine")
        self.assertEqual(len(rec.capabilities), 2)

    def test_service_registry_status_update(self):
        sr = ServiceRegistry()
        sr.register_service("s1", "1.0.0")
        sr.update_status("s1", "degraded")
        self.assertEqual(sr.get_service("s1").status, "degraded")

    def test_dependency_graph_topology(self):
        dgm = DependencyGraphManager()
        topo = dgm.visualize_topology()
        self.assertIn("SecurityEngine", topo)
        self.assertIn("ExecutionEngine", topo)

    def test_dependency_graph_failure_impact(self):
        dgm = DependencyGraphManager()
        impact = dgm.calculate_failure_impact("SecurityEngine")
        self.assertIn("AgentRuntime", impact)

    def test_dependency_graph_recovery_order(self):
        dgm = DependencyGraphManager()
        order = dgm.suggest_recovery_order()
        self.assertTrue(len(order) >= 5)

    def test_health_manager_scoring_healthy(self):
        sr = ServiceRegistry()
        sr.register_service("e1", "1.0", status="healthy")
        sr.register_service("e2", "1.0", status="healthy")

        hm = HealthManager(service_registry=sr)
        score = hm.evaluate_system_health()
        self.assertEqual(score.overall_score, 100.0)
        self.assertTrue(score.healthy)

    def test_health_manager_scoring_degraded(self):
        sr = ServiceRegistry()
        sr.register_service("e1", "1.0", status="healthy")
        sr.register_service("e2", "1.0", status="degraded")

        hm = HealthManager(service_registry=sr)
        score = hm.evaluate_system_health()
        self.assertEqual(score.overall_score, 80.0)

    def test_lifecycle_controller_boot_and_shutdown(self):
        lc = LifecycleController()
        inits = []
        lc.register_subsystem("SecurityEngine", lambda: inits.append("sec"))

        self.assertTrue(lc.boot())
        self.assertEqual(lc.state_machine.current_state, SystemState.READY)
        self.assertIn("sec", inits)

        self.assertTrue(lc.shutdown())
        self.assertEqual(lc.state_machine.current_state, SystemState.OFFLINE)

    def test_configuration_manager_defaults(self):
        cm = ConfigurationManager()
        self.assertEqual(cm.get("runtime.workers"), 8)
        self.assertTrue(cm.get("security.strict_mode"))

    def test_configuration_manager_overrides(self):
        cm = ConfigurationManager()
        cm.set_override("runtime.workers", 16)
        self.assertEqual(cm.get("runtime.workers"), 16)

    def test_environment_manager_types(self):
        em = EnvironmentManager(current_env=EnvironmentType.PRODUCTION)
        self.assertTrue(em.is_production())

    def test_feature_flag_manager_toggles(self):
        ffm = FeatureFlagManager()
        self.assertTrue(ffm.is_enabled("enable_strict_security_scan"))
        ffm.set_flag("enable_strict_security_scan", False)
        self.assertFalse(ffm.is_enabled("enable_strict_security_scan"))

    def test_resource_manager_allocation(self):
        rm = ResourceManager(max_workers=2)
        self.assertTrue(rm.request_worker())
        self.assertTrue(rm.request_worker())
        self.assertFalse(rm.request_worker())  # Exhausted

        rm.release_worker()
        self.assertTrue(rm.request_worker())

    def test_task_governor_approval(self):
        tg = TaskGovernor()
        # Admin identity allowed
        from security.identity_manager import IdentityType
        from security.access_control import SecurityRole
        rec = tg.security_engine.register_identity("AdminUser", IdentityType.HUMAN, [SecurityRole.SYSTEM_ADMIN], custom_id="admin_usr")
        dec = tg.evaluate_task("admin_usr", PermissionAction.READ)
        self.assertTrue(dec.approved)

    def test_policy_orchestrator_unification(self):
        po = PolicyOrchestrator()
        res = po.evaluate_unified_policy("developer", "read", "src/main.py")
        self.assertTrue(res.allowed)

    def test_event_coordinator_aggregation(self):
        ec = EventCoordinator()
        ec.record_event("TaskStarted", {"task": "t1"})
        timeline = ec.get_timeline("TaskStarted")
        self.assertEqual(len(timeline), 1)

    def test_dashboard_api_overview(self):
        dapi = DashboardAPI()
        overview = dapi.get_system_overview()
        self.assertEqual(overview["system_state"], "INITIALIZING")
        self.assertTrue(overview["overall_health_score"] >= 0.0)

    def test_runtime_manager_engine_registration(self):
        rm = RuntimeManager()
        rm.register_engine("SecurityEngine", instance="sec_inst")
        self.assertEqual(rm.get_engine("SecurityEngine"), "sec_inst")

    def test_factory_controller_start_stop(self):
        fc = FactoryController()
        self.assertTrue(fc.start_factory())
        self.assertEqual(fc.state_machine.current_state, SystemState.READY)
        self.assertTrue(fc.stop_factory())

    def test_control_engine_master_facade(self):
        ce = ControlEngine(workspace_root=self.temp_workspace)
        self.assertTrue(ce.boot())
        status = ce.get_status()
        self.assertEqual(status["system_state"], "READY")
        self.assertTrue(ce.shutdown())

    def test_backward_compatibility(self):
        ce = ControlEngine(workspace_root=self.temp_workspace)
        self.assertIsNotNone(ce.runtime_manager)
        self.assertIsNotNone(ce.task_governor)

if __name__ == "__main__":
    unittest.main()
