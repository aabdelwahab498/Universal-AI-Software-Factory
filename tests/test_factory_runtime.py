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

from core.context import RuntimeContext
from core.state_manager import RuntimeStateManager, InvalidStateTransitionError
from core.memory import RuntimeMemory, CheckpointManager
from models.execution import TaskStatus, ExecutionStatus, Task, Workflow, ExecutionPlan, ExecutionResult
from events.event_bus import (
    EventBus,
    ExecutionStarted,
    ExecutionFinished,
    TaskCreated,
    TaskCompleted,
    TaskFailed,
    ProjectLoaded,
    ProviderRegistered,
    AgentRegistered
)
from runtime_registry.runtime_registry import RuntimeRegistry
from providers.provider_manager import ProviderManager
from interfaces.base import BaseAgent, BaseProvider, BasePlugin, BaseDriver

class TestFactoryRuntime(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.temp_workspace = Path(self.temp_dir)

        # Create agents & projects dir in temp workspace
        (self.temp_workspace / "agents" / "frontend-agent").mkdir(parents=True)
        (self.temp_workspace / "agents" / "backend-agent").mkdir(parents=True)
        (self.temp_workspace / "projects").mkdir(parents=True)

        reg_file = self.temp_workspace / "projects" / "registry.json"
        reg_file.write_text('{"projects": [{"name": "test-project", "path": "projects/test-project"}]}', encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_runtime_context(self):
        ctx = RuntimeContext(project_id="p1", workflow_id="w1")
        self.assertEqual(ctx.project_id, "p1")
        self.assertEqual(ctx.workflow_id, "w1")
        self.assertEqual(ctx.execution_state, ExecutionStatus.INITIALIZING)

        ctx_dict = ctx.to_dict()
        reconstructed = RuntimeContext.from_dict(ctx_dict)
        self.assertEqual(reconstructed.execution_id, ctx.execution_id)
        self.assertEqual(reconstructed.project_id, ctx.project_id)

    def test_execution_models(self):
        t1 = Task(name="build_ui", agent="frontend-agent", status=TaskStatus.PENDING)
        t2 = Task(name="build_api", agent="backend-agent", status=TaskStatus.PENDING)
        
        wf = Workflow(name="feature_workflow", tasks=[t1, t2])
        self.assertEqual(len(wf.tasks), 2)

        plan = ExecutionPlan(workflow_id=wf.id, tasks=[t1, t2])
        self.assertEqual(len(plan.tasks), 2)

        res = ExecutionResult(execution_id="e1", status=ExecutionStatus.COMPLETED, duration_ms=150.0)
        self.assertEqual(res.status, ExecutionStatus.COMPLETED)

    def test_state_manager(self):
        ctx = RuntimeContext()
        sm = RuntimeStateManager(ctx)

        # INITIALIZING -> RUNNING
        asyncio.run(sm.transition_to(ExecutionStatus.RUNNING))
        self.assertEqual(sm.current_state, ExecutionStatus.RUNNING)

        # RUNNING -> WAITING
        asyncio.run(sm.transition_to(ExecutionStatus.WAITING))
        self.assertEqual(sm.current_state, ExecutionStatus.WAITING)

        # WAITING -> COMPLETED is invalid (must go via RUNNING)
        with self.assertRaises(InvalidStateTransitionError):
            asyncio.run(sm.transition_to(ExecutionStatus.COMPLETED))

        # WAITING -> RUNNING -> COMPLETED
        asyncio.run(sm.transition_to(ExecutionStatus.RUNNING))
        asyncio.run(sm.transition_to(ExecutionStatus.COMPLETED))
        self.assertEqual(sm.current_state, ExecutionStatus.COMPLETED)

    def test_event_bus(self):
        bus = EventBus()
        events_received = []

        def handler(evt):
            events_received.append(evt)

        async def async_test():
            bus.subscribe(ExecutionStarted, handler)
            bus.subscribe("TaskCreated", handler)

            await bus.publish(ExecutionStarted(payload={"execution_id": "123"}))
            await bus.emit("TaskCreated", {"task_id": "t1"})

        asyncio.run(async_test())
        self.assertEqual(len(events_received), 2)
        self.assertEqual(events_received[0].name, "ExecutionStarted")
        self.assertEqual(events_received[1].name, "TaskCreated")

    def test_runtime_memory_and_checkpoint(self):
        ctx = RuntimeContext(project_id="chk_project")
        mem = RuntimeMemory(self.temp_workspace / ".factory_memory")
        mem.store_execution_state(ctx, {"key": "val"})

        restored = mem.restore_execution_state(ctx.execution_id)
        self.assertIsNotNone(restored)
        self.assertEqual(restored["context"]["project_id"], "chk_project")

        # Checkpoint manager
        chk_file = self.temp_workspace / ".factory_state.json"
        chk_mgr = CheckpointManager(chk_file)
        saved_path = chk_mgr.save(ctx)
        self.assertTrue(saved_path.exists())

        resumed_ctx = chk_mgr.resume()
        self.assertIsNotNone(resumed_ctx)
        self.assertEqual(resumed_ctx.execution_id, ctx.execution_id)

    def test_runtime_registry(self):
        reg = RuntimeRegistry(self.temp_workspace)
        agents = reg.list_agents()
        self.assertIn("frontend-agent", agents)
        self.assertIn("backend-agent", agents)

        projects = reg.list_projects()
        self.assertIn("test-project", projects)

        reg.register_capability("react_ui", ["frontend-agent"])
        mapped = reg.get_agents_for_capability("react_ui")
        self.assertIn("frontend-agent", mapped)

    def test_provider_manager(self):
        pm = ProviderManager()
        self.assertTrue(pm.is_provider_registered("gemini"))
        self.assertTrue(pm.is_provider_registered("openai"))
        self.assertTrue(pm.is_provider_registered("claude"))
        self.assertTrue(pm.is_provider_registered("ollama"))
        self.assertTrue(pm.is_provider_registered("vllm"))

        providers = pm.list_registered_providers()
        self.assertIn("azure_openai", providers)
        self.assertIn("openrouter", providers)

if __name__ == "__main__":
    unittest.main()
