import asyncio
import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional

from core.context import RuntimeContext
from core.state_manager import RuntimeStateManager
from core.memory import RuntimeMemory, CheckpointManager
from events.event_bus import (
    EventBus,
    WorkflowLoaded,
    ExecutionPlanned,
    DAGBuilt,
    TasksScheduled,
    QueueCreated,
    PlanningCompleted,
    ExecutionStarted
)
from models.execution import ExecutionStatus, ExecutionPlan
from models.workflow_graph import WorkflowGraph
from queue.execution_queue import ExecutionQueue
from scheduler.scheduler import RuntimeScheduler, SchedulingPolicy
from scheduler.dag_engine import DAGEngine

from .workflow_loader import RuntimeWorkflowLoader
from .execution_planner import ExecutionPlanner
from .dependency_resolver import DependencyResolver

class RuntimeOrchestrator:
    """
    Master Runtime Orchestrator (Runtime v0.3 Brain).
    Coordinates workflow loading, execution planning, dependency resolution,
    DAG generation, queue scheduling, and memory checkpointing.
    NEVER executes tasks. Planning and coordination only.
    """
    def __init__(
        self,
        event_bus: Optional[EventBus] = None,
        memory: Optional[RuntimeMemory] = None,
        checkpoint_manager: Optional[CheckpointManager] = None,
        scheduler_policy: SchedulingPolicy = SchedulingPolicy.DEPENDENCY,
        workspace_root: Optional[Path] = None
    ):
        self.workspace_root = workspace_root or Path(__file__).resolve().parent.parent.parent
        self.event_bus = event_bus or EventBus()
        self.memory = memory or RuntimeMemory(self.workspace_root / ".factory_memory")
        self.checkpoint_manager = checkpoint_manager or CheckpointManager(self.workspace_root / ".factory_state.json")

        self.workflow_loader = RuntimeWorkflowLoader(self.workspace_root / "factory-core" / "workflows")
        self.planner = ExecutionPlanner(DependencyResolver())
        self.scheduler = RuntimeScheduler(policy=scheduler_policy)

    async def plan_execution(
        self,
        feature_name: str,
        project_name: str = "default_project",
        workflow_name: str = "feature_development"
    ) -> Dict[str, Any]:
        """
        Executes the full planning lifecycle:
        Workflow Loading -> Plan Creation -> Dependency Graphing -> DAG Engine -> Queue Scheduling -> Checkpoint Persistence
        """
        # 1. Create Runtime Context
        context = RuntimeContext(
            project_id=project_name,
            workflow_id=workflow_name,
            execution_state=ExecutionStatus.INITIALIZING,
            metadata={"feature_name": feature_name, "stage": "Planning Phase"}
        )
        state_manager = RuntimeStateManager(context, self.event_bus)

        await self.event_bus.publish(ExecutionStarted(payload=context.to_dict()))
        await state_manager.transition_to(ExecutionStatus.RUNNING, reason="Starting Planning Phase")

        # 2. Load Workflow
        parsed_wf = None
        try:
            parsed_wf = self.workflow_loader.parse_workflow(workflow_name)
            await self.event_bus.publish(WorkflowLoaded(payload={"workflow_name": workflow_name, "task_count": len(parsed_wf.tasks)}))
        except Exception:
            # Fallback if specific file missing
            pass

        # 3. Build Execution Plan
        custom_tasks = parsed_wf.tasks if parsed_wf and parsed_wf.tasks else None
        plan: ExecutionPlan = self.planner.create_plan(
            feature_name=feature_name,
            project_name=project_name,
            workflow_name=workflow_name,
            custom_tasks=custom_tasks
        )
        await self.event_bus.publish(ExecutionPlanned(payload={"plan_id": plan.plan_id, "tasks": [t.name for t in plan.tasks]}))

        # 4. Build DAG WorkflowGraph & Validate Dependency Tree
        graph: WorkflowGraph = self.planner.build_graph(plan)
        dag_engine = DAGEngine(graph)

        # Validate DAG & Cycle Detection
        cycle = dag_engine.detect_cycles()
        if cycle:
            await state_manager.transition_to(ExecutionStatus.FAILED, reason=f"DAG Cycle Detected: {cycle}")
            raise ValueError(f"Circular dependency detected in graph: {cycle}")

        await self.event_bus.publish(DAGBuilt(payload=graph.export_structure()))

        # 5. Schedule Tasks into Queue
        queue: ExecutionQueue = self.scheduler.schedule(graph)
        await self.event_bus.publish(TasksScheduled(payload={"queue_id": queue.queue_id, "scheduled_count": queue.size()}))
        await self.event_bus.publish(QueueCreated(payload=queue.to_dict()))

        # 6. Store Memory & Checkpoint State
        self.memory.store_execution_state(
            context,
            extra_data={
                "plan": plan.to_dict(),
                "graph": graph.to_dict(),
                "queue": queue.to_dict()
            }
        )
        saved_checkpoint = self.checkpoint_manager.save(context=context, plan=plan, tasks=plan.tasks)

        # 7. Transition State & Finish Planning
        await state_manager.transition_to(ExecutionStatus.COMPLETED, reason="Planning Completed Successfully")
        await self.event_bus.publish(PlanningCompleted(payload={
            "execution_id": context.execution_id,
            "checkpoint": str(saved_checkpoint),
            "queued_tasks": queue.size()
        }))

        return {
            "context": context.to_dict(),
            "plan": plan.to_dict(),
            "graph": graph.to_dict(),
            "queue": queue.to_dict(),
            "checkpoint_file": str(saved_checkpoint),
            "status": "PLANNING_COMPLETED"
        }

    async def execute_plan(
        self,
        feature_name: str,
        project_name: str = "default_project",
        workflow_name: str = "feature_development",
        worker_count: int = 4
    ) -> Dict[str, Any]:
        """
        Executes the complete planning and execution lifecycle:
        plan_execution() -> RuntimeExecutionEngine.execute_plan()
        """
        # 1. Run planning phase
        plan_res = await self.plan_execution(feature_name, project_name, workflow_name)

        plan = ExecutionPlan.from_dict(plan_res["plan"])
        graph = WorkflowGraph.from_dict(plan_res["graph"])
        queue = ExecutionQueue.from_dict(plan_res["queue"])
        context = RuntimeContext.from_dict(plan_res["context"])

        # 2. Instantiate and run ExecutionEngine
        from execution.execution_engine import RuntimeExecutionEngine

        engine = RuntimeExecutionEngine(
            event_bus=self.event_bus,
            memory=self.memory,
            checkpoint_manager=self.checkpoint_manager,
            worker_count=worker_count,
            workspace_root=self.workspace_root
        )

        session = await engine.execute_plan(plan, graph, queue, context)

        return {
            "session": session.to_dict(),
            "plan": plan_res["plan"],
            "checkpoint_file": plan_res["checkpoint_file"],
            "status": session.status.value if hasattr(session.status, 'value') else str(session.status)
        }
