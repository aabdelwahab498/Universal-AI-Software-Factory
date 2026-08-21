import sys
import asyncio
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

from models.workflow_graph import WorkflowNode, NodePriority
from events.event_bus import EventBus, AgentStarted, AgentBusy, AgentIdle
from agent_runtime.agent_registry import AgentRegistry, AgentMetadata
from agent_runtime.capability_matcher import CapabilityMatcher
from agent_runtime.lifecycle_manager import LifecycleManager, AgentLifecycleState, InvalidAgentTransitionError
from agent_runtime.permission_manager import PermissionManager, AgentPermissions, PermissionDeniedError
from agent_runtime.context_manager import ContextManager
from agent_runtime.session_manager import SessionManager
from agent_runtime.communication_bus import AgentCommunicationBus, AgentMessage, MessageType
from agent_runtime.execution_router import ExecutionRouter
from agent_runtime.agent_loader import AgentLoader
from agent_runtime.agent_manager import AgentManager

class TestAgentRuntime(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.temp_workspace = Path(self.temp_dir)
        (self.temp_workspace / "agents").mkdir(parents=True)

        # Create dummy agent definitions in temporary workspace
        (self.temp_workspace / "agents" / "architect-agent.md").write_text("""# Architect Agent
Responsible for software architecture design and system blueprints.
""", encoding="utf-8")

        (self.temp_workspace / "agents" / "backend-agent.md").write_text("""# Backend Agent
Responsible for ASP.NET Core API implementation and business logic.
""", encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_agent_discovery_and_registry(self):
        registry = AgentRegistry(self.temp_workspace / "agents")
        agents = registry.discover_agents()
        self.assertEqual(len(agents), 2)
        
        architect_meta = registry.get_agent_metadata("architect-agent")
        self.assertIsNotNone(architect_meta)
        self.assertIn("architecture_design", architect_meta.capabilities)

    def test_capability_matcher_and_confidence_scoring(self):
        registry = AgentRegistry(self.temp_workspace / "agents")
        registry.discover_agents()
        matcher = CapabilityMatcher(registry)

        node = WorkflowNode(id="n1", name="Design Architecture", agent="architect-agent")
        match_res = matcher.match_agent(node)

        self.assertEqual(match_res.agent_id, "architect-agent")
        self.assertTrue(match_res.confidence_score >= 0.6)
        self.assertFalse(match_res.is_fallback)

    def test_fallback_agent_selection(self):
        registry = AgentRegistry(self.temp_workspace / "agents")
        matcher = CapabilityMatcher(registry, fallback_agent_id="factory-orchestrator-agent")

        node = WorkflowNode(id="n_unknown", name="Unknown Custom Task", agent="nonexistent-agent")
        match_res = matcher.match_agent(node)

        self.assertEqual(match_res.agent_id, "factory-orchestrator-agent")
        self.assertTrue(match_res.is_fallback)

    def test_lifecycle_manager_transitions(self):
        lm = LifecycleManager()
        lm.set_state("agent_1", AgentLifecycleState.REGISTERED)

        lm.transition_to("agent_1", AgentLifecycleState.LOADED)
        self.assertEqual(lm.get_state("agent_1"), AgentLifecycleState.LOADED)

        lm.transition_to("agent_1", AgentLifecycleState.IDLE)
        lm.transition_to("agent_1", AgentLifecycleState.BUSY)
        self.assertEqual(lm.get_state("agent_1"), AgentLifecycleState.BUSY)

        with self.assertRaises(InvalidAgentTransitionError):
            lm.transition_to("agent_1", AgentLifecycleState.REGISTERED)

    def test_permission_manager_path_validation(self):
        pm = PermissionManager()
        perms = AgentPermissions(
            read_paths=["projects/*"],
            write_paths=["projects/app/*"],
            forbidden_paths=["/etc/*", "C:\\Windows\\*"]
        )
        pm.set_agent_permissions("backend-agent", perms)

        self.assertTrue(pm.validate_path_access("backend-agent", "projects/app/Controllers/API.cs", "write"))

        with self.assertRaises(PermissionDeniedError):
            pm.validate_path_access("backend-agent", "C:\\Windows\\System32\\cmd.exe", "read")

    def test_context_manager_isolation(self):
        cm = ContextManager()
        ctx1 = cm.get_or_create_context("agent_1", "proj_a")
        ctx2 = cm.get_or_create_context("agent_2", "proj_b")

        cm.append_conversation("agent_1", "user", "Design architecture")
        self.assertEqual(len(ctx1.conversation_state), 1)
        self.assertEqual(len(ctx2.conversation_state), 0)  # Isolated!

    def test_session_manager_session_restore(self):
        sm = SessionManager()
        sess = sm.start_session("backend-agent")
        sm.record_task_completion("backend-agent", ["artifact1.md"])
        sm.end_session("backend-agent")

        self.assertEqual(sess.tasks_executed, 1)

        restored = sm.restore_session(sess.to_dict())
        self.assertEqual(restored.agent_id, "backend-agent")

    def test_communication_bus_messaging(self):
        bus = AgentCommunicationBus()
        messages_received = []

        def handler(msg: AgentMessage):
            messages_received.append(msg)

        bus.subscribe("frontend-agent", handler)
        msg = AgentMessage(sender_id="backend-agent", receiver_id="frontend-agent", payload={"api": "ready"})
        bus.publish(msg)

        self.assertEqual(len(messages_received), 1)
        self.assertEqual(messages_received[0].payload["api"], "ready")

    def test_execution_router_dispatch(self):
        registry = AgentRegistry(self.temp_workspace / "agents")
        registry.discover_agents()
        router = ExecutionRouter(registry)

        node = WorkflowNode(id="n1", name="Backend API", agent="backend-agent")
        context = {"project_id": "demo_project"}

        res = asyncio.run(router.route_and_execute(node, context))
        self.assertEqual(res["status"], "COMPLETED")

    def test_agent_loader_hot_reload(self):
        registry = AgentRegistry(self.temp_workspace / "agents")
        loader = AgentLoader(registry)
        loader.discover_and_load_all()

        # Add new agent markdown file dynamically
        (self.temp_workspace / "agents" / "security-agent.md").write_text("# Security Agent\nAudits vulnerabilities", encoding="utf-8")

        res = loader.hot_reload()
        self.assertEqual(res["added_count"], 1)
        self.assertIn("security-agent", res["added_agents"])

    def test_agent_manager_telemetry(self):
        am = AgentManager(workspace_root=self.temp_workspace)
        telemetry = am.get_telemetry()
        self.assertTrue(telemetry["total_agents"] >= 2)
        self.assertIn("architect-agent", telemetry["agent_states"])

    def test_event_bus_agent_notifications(self):
        bus = EventBus()
        events = []

        def handler(evt):
            events.append(evt)

        bus.subscribe(AgentStarted, handler)
        bus.subscribe(AgentBusy, handler)
        bus.subscribe(AgentIdle, handler)

        am = AgentManager(event_bus=bus, workspace_root=self.temp_workspace)
        node = WorkflowNode(id="n1", name="Build API", agent="backend-agent")

        res = asyncio.run(am.execute_task_with_agent(node, {"project_id": "p1"}))
        self.assertEqual(res["status"], "COMPLETED")
        self.assertTrue(len(events) >= 3)

    def test_full_agent_runtime_integration(self):
        am = AgentManager(workspace_root=self.temp_workspace)
        node = WorkflowNode(id="n1", name="System Design", agent="architect-agent")
        res = asyncio.run(am.execute_task_with_agent(node, {"project_id": "test_app"}))
        self.assertEqual(res["status"], "COMPLETED")

if __name__ == "__main__":
    unittest.main()
