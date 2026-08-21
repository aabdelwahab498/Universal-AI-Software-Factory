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

from models.execution import ExecutionStatus, TaskStatus, ExecutionPlan, Task
from models.workflow_graph import WorkflowGraph, WorkflowNode, NodePriority
from queue.execution_queue import ExecutionQueue
from core.context import RuntimeContext
from core.memory import CheckpointManager
from events.event_bus import (
    EventBus,
    ExecutionStarted,
    ExecutionCompleted,
    TaskStarted,
    TaskFinished,
    WorkerStarted
)

from execution.execution_session import ExecutionSession
from execution.execution_result import ExecutionResult
from execution.timeout_manager import TimeoutManager
from execution.retry_manager import RetryManager, RetryPolicy
from execution.execution_monitor import ExecutionMonitor
from execution.task_executor import TaskExecutor
from execution.worker import Worker, WorkerState
from execution.worker_pool import WorkerPool
from execution.execution_engine import RuntimeExecutionEngine
from orchestrator.orchestrator import RuntimeOrchestrator

class TestExecutionEngine(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.temp_workspace = Path(self.temp_dir)
        (self.temp_workspace / "factory-core" / "workflows").mkdir(parents=True)

        dummy_wf = (self.temp_workspace / "factory-core" / "workflows" / "feature_development.md")
        dummy_wf.write_text("""# Feature Development Workflow
### Step 1: Design Architecture
### Step 2: Database Schema
### Step 3: Backend API
""", encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_execution_session_and_result(self):
        sess = ExecutionSession(project_id="p1", workflow_id="w1")
        sess.start()
        self.assertEqual(sess.status, ExecutionStatus.EXECUTING)

        sess.record_task_complete()
        sess.complete(ExecutionStatus.COMPLETED)
        self.assertEqual(sess.completed_tasks, 1)
        self.assertEqual(sess.status, ExecutionStatus.COMPLETED)

        res = ExecutionResult(task_id="t1", agent="backend-agent", status=TaskStatus.COMPLETED, duration=0.5)
        self.assertEqual(res.status, TaskStatus.COMPLETED)

    def test_retry_manager(self):
        rm = RetryManager(policy=RetryPolicy.EXPONENTIAL_BACKOFF, max_retries=3, base_delay=0.01)
        self.assertTrue(rm.should_retry(0, ValueError("error")))
        self.assertTrue(rm.should_retry(2, ValueError("error")))
        self.assertFalse(rm.should_retry(3, ValueError("error")))

        delay1 = rm.calculate_delay(1)
        delay2 = rm.calculate_delay(2)
        self.assertTrue(delay2 > delay1)

    def test_timeout_manager(self):
        tm = TimeoutManager(default_task_timeout=0.1)
        
        async def fast_task():
            await asyncio.sleep(0.01)
            return "ok"

        async def slow_task():
            await asyncio.sleep(0.3)
            return "slow"

        fast_res = asyncio.run(tm.run_with_timeout(fast_task(), 0.5))
        self.assertEqual(fast_res, "ok")

        with self.assertRaises(TimeoutError):
            asyncio.run(tm.run_with_timeout(slow_task(), 0.05))

    def test_execution_monitor(self):
        mon = ExecutionMonitor()
        mon.record_task_start()
        mon.record_task_complete(duration=1.5)
        mon.record_task_start()
        mon.record_task_fail(duration=0.5)

        summary = mon.get_metrics_summary()
        self.assertEqual(summary["completed_tasks"], 1)
        self.assertEqual(summary["failed_tasks"], 1)
        self.assertEqual(summary["success_rate_percent"], 50.0)

    def test_worker_and_worker_pool(self):
        node = WorkflowNode(id="n1", name="Build UI", agent="frontend-agent")
        ctx = {"project_id": "test_proj"}

        async def test_worker():
            w = Worker(worker_id="w1")
            res = await w.run_task(node, ctx)
            return res

        res = asyncio.run(test_worker())
        self.assertEqual(res.status, TaskStatus.COMPLETED)

        # Worker Pool
        pool = WorkerPool(size=2)
        health = pool.get_health_status()
        self.assertEqual(health["pool_size"], 2)

        async def test_batch():
            nodes = [
                WorkflowNode(id="n1", name="Task 1"),
                WorkflowNode(id="n2", name="Task 2")
            ]
            return await pool.execute_batch(nodes, ctx)

        batch_res = asyncio.run(test_batch())
        self.assertEqual(len(batch_res), 2)
        pool.shutdown()

    def test_runtime_execution_engine_plan_execution(self):
        bus = EventBus()
        events_received = []

        def handler(evt):
            events_received.append(evt)

        bus.subscribe(ExecutionStarted, handler)
        bus.subscribe(TaskStarted, handler)
        bus.subscribe(ExecutionCompleted, handler)

        engine = RuntimeExecutionEngine(
            event_bus=bus,
            worker_count=2,
            workspace_root=self.temp_workspace
        )

        n1 = WorkflowNode(id="n1", name="Task 1", priority=NodePriority.HIGH)
        n2 = WorkflowNode(id="n2", name="Task 2", dependencies=["n1"])
        graph = WorkflowGraph()
        graph.add_node(n1)
        graph.add_node(n2)
        graph.add_edge("n1", "n2")

        plan = ExecutionPlan(
            plan_id="p1",
            workflow_id="feature_development",
            tasks=[Task(id=n1.id, name=n1.name), Task(id=n2.id, name=n2.name)],
            metadata={"project_name": "test_app"}
        )
        queue = ExecutionQueue()

        async def run_engine():
            return await engine.execute_plan(plan, graph, queue)

        session = asyncio.run(run_engine())
        self.assertEqual(session.status, ExecutionStatus.COMPLETED)
        self.assertEqual(session.completed_tasks, 2)
        self.assertTrue(len(events_received) >= 3)

        # Verify Checkpoint Saved
        chk_mgr = CheckpointManager(self.temp_workspace / ".factory_state.json")
        restored = chk_mgr.restore()
        self.assertIsNotNone(restored)

    def test_orchestrator_execute_plan_integration(self):
        orchestrator = RuntimeOrchestrator(workspace_root=self.temp_workspace)

        async def run_full_flow():
            return await orchestrator.execute_plan("user-login", "demo_proj", "feature_development", worker_count=2)

        res = asyncio.run(run_full_flow())
        self.assertEqual(res["status"], ExecutionStatus.COMPLETED.value)
        self.assertEqual(res["session"]["completed_tasks"], 3)

if __name__ == "__main__":
    unittest.main()
