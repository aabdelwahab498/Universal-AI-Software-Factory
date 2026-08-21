# factory-runtime/orchestration/task_orchestrator.py
"""Task Orchestration Engine - Dependency Graph Planning, Agent Assignment & Parallel Execution."""

from __future__ import annotations
import uuid
import time
from typing import Dict, List, Any, Optional, Set
from enum import Enum
from dataclasses import dataclass, field
from .agent_roles import AgentRoleRegistry, AgentRoleDefinition


class TaskState(str, Enum):
    CREATED = "CREATED"
    PLANNED = "PLANNED"
    ASSIGNED = "ASSIGNED"
    RUNNING = "RUNNING"
    WAITING = "WAITING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


@dataclass
class OrchestratedTask:
    task_id: str
    project_id: str
    name: str
    description: str
    assigned_role: str
    dependencies: List[str] = field(default_factory=list)
    state: TaskState = TaskState.CREATED
    output_data: Dict[str, Any] = field(default_factory=dict)
    error_message: Optional[str] = None
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_id": self.task_id,
            "project_id": self.project_id,
            "name": self.name,
            "description": self.description,
            "assigned_role": self.assigned_role,
            "dependencies": self.dependencies,
            "state": self.state.value,
            "output_data": self.output_data,
            "error_message": self.error_message,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }


class TaskOrchestratorEngine:
    """Manages multi-agent task planning, dependency execution DAGs, agent assignment, and state transitions."""

    def __init__(self, role_registry: Optional[AgentRoleRegistry] = None) -> None:
        self.role_registry = role_registry or AgentRoleRegistry()
        self.tasks: Dict[str, OrchestratedTask] = {}

    def create_task(
        self,
        project_id: str,
        name: str,
        description: str,
        assigned_role: str,
        dependencies: Optional[List[str]] = None
    ) -> OrchestratedTask:
        task_id = f"task-{uuid.uuid4().hex[:8]}"
        task = OrchestratedTask(
            task_id=task_id,
            project_id=project_id,
            name=name,
            description=description,
            assigned_role=assigned_role.lower(),
            dependencies=dependencies or [],
            state=TaskState.CREATED
        )
        self.tasks[task_id] = task
        return task

    def plan_project_workflow(self, project_id: str, project_name: str, requirements: str) -> List[OrchestratedTask]:
        """Automatically builds standard 6-phase engineering workflow DAG for a project."""
        t1 = self.create_task(project_id, "Requirements Analysis", f"Understand requirements for {project_name}", "product_analyst")
        t2 = self.create_task(project_id, "System Architecture", f"Design architecture for {project_name}", "solution_architect", dependencies=[t1.task_id])
        t3 = self.create_task(project_id, "Backend API & Logic", f"Implement backend for {project_name}", "backend_engineer", dependencies=[t2.task_id])
        t4 = self.create_task(project_id, "Frontend Interface", f"Implement UI for {project_name}", "frontend_engineer", dependencies=[t2.task_id])
        t5 = self.create_task(project_id, "QA & Test Automation", f"Test implementation for {project_name}", "qa_engineer", dependencies=[t3.task_id, t4.task_id])
        t6 = self.create_task(project_id, "Security Audit", f"Audit security for {project_name}", "security_reviewer", dependencies=[t5.task_id])

        for t in [t1, t2, t3, t4, t5, t6]:
            t.state = TaskState.PLANNED
            t.updated_at = time.time()

        return [t1, t2, t3, t4, t5, t6]

    def get_executable_tasks(self, project_id: str) -> List[OrchestratedTask]:
        executable: List[OrchestratedTask] = []
        completed_ids = {t.task_id for t in self.tasks.values() if t.project_id == project_id and t.state == TaskState.COMPLETED}

        for t in self.tasks.values():
            if t.project_id == project_id and t.state in (TaskState.PLANNED, TaskState.ASSIGNED):
                if all(dep in completed_ids for dep in t.dependencies):
                    executable.append(t)

        return executable

    def update_task_state(self, task_id: str, state: TaskState, output_data: Optional[Dict[str, Any]] = None, error_message: Optional[str] = None) -> OrchestratedTask:
        if task_id not in self.tasks:
            raise KeyError(f"Task {task_id} not found in orchestrator.")

        task = self.tasks[task_id]
        task.state = state
        task.updated_at = time.time()
        if output_data:
            task.output_data.update(output_data)
        if error_message:
            task.error_message = error_message

        return task
