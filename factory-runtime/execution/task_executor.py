import time
import datetime
from pathlib import Path
from typing import Dict, Any, Optional, List
from models.execution import TaskStatus
from models.workflow_graph import WorkflowNode
from interfaces.base import BaseAgent
from .execution_result import ExecutionResult

class TaskExecutor:
    def __init__(
        self,
        workspace_root: Optional[Path] = None,
        execution_router: Optional[Any] = None
    ):
        self.workspace_root = workspace_root or Path(__file__).resolve().parent.parent.parent
        self.execution_router = execution_router

    async def execute(
        self,
        node: WorkflowNode,
        context: Dict[str, Any],
        agent_instance: Optional[BaseAgent] = None
    ) -> ExecutionResult:
        """
        Executes a single task node within the given context.
        Calls agent_instance if provided, otherwise performs deterministic execution simulation.
        Returns ExecutionResult.
        """
        start_time = time.time()
        logs: List[str] = [f"[{datetime.datetime.now(datetime.timezone.utc).isoformat()}] Task '{node.name}' started on agent '{node.agent}'"]
        errors: List[str] = []
        warnings: List[str] = []
        files_changed: List[str] = []
        artifacts: List[str] = []

        try:
            # Load project context files if available
            proj_id = context.get("project_id", "default_project")
            proj_dir = self.workspace_root / "projects" / proj_id
            if proj_dir.exists():
                logs.append(f"Loaded project context from '{proj_dir.name}'")

            # Invoke agent via router or instance
            if self.execution_router and not agent_instance:
                logs.append(f"Routing task execution via ExecutionRouter for node '{node.name}'")
                agent_res = await self.execution_router.route_and_execute(node, context)
                files_changed = agent_res.get("files_changed", [])
                artifacts = agent_res.get("artifacts", [])
                if "logs" in agent_res:
                    logs.extend(agent_res["logs"])
            elif agent_instance:
                logs.append(f"Invoking active agent instance '{agent_instance.agent_name}'")
                agent_res = await agent_instance.execute_task(
                    task_input={"node_id": node.id, "node_name": node.name, "payload": node.metadata},
                    context=context
                )
                files_changed = agent_res.get("files_changed", [])
                artifacts = agent_res.get("artifacts", [])
                if "logs" in agent_res:
                    logs.extend(agent_res["logs"])
            else:
                # Deterministic execution path
                logs.append(f"Executing step '{node.name}' for agent tier '{node.agent}'")
                if "error_trigger" in node.metadata and node.metadata["error_trigger"]:
                    raise RuntimeError(f"Simulated execution error in node {node.name}")
                
                # Mock file modification tracking based on agent domain
                if "frontend" in node.agent:
                    files_changed.append(f"projects/{proj_id}/src/App.tsx")
                elif "backend" in node.agent:
                    files_changed.append(f"projects/{proj_id}/Controllers/FeatureController.cs")
                elif "database" in node.agent:
                    files_changed.append(f"projects/{proj_id}/database/migrations/001_init.sql")

                artifacts.append(f"artifacts/{node.name}_output.md")

            status = TaskStatus.COMPLETED

        except Exception as e:
            status = TaskStatus.FAILED
            errors.append(str(e))
            logs.append(f"[ERROR] Task '{node.name}' execution failed: {str(e)}")

        duration = time.time() - start_time
        logs.append(f"[{datetime.datetime.now(datetime.timezone.utc).isoformat()}] Task '{node.name}' finished with status '{status.value}' in {duration:.3f}s")

        return ExecutionResult(
            task_id=node.id,
            agent=node.agent,
            status=status,
            duration=duration,
            files_changed=files_changed,
            artifacts=artifacts,
            logs=logs,
            metrics={"duration_ms": duration * 1000},
            errors=errors,
            warnings=warnings,
            retry_count=node.metadata.get("current_retries", 0)
        )
