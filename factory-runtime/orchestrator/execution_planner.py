import uuid
from typing import Dict, Any, List, Optional
from models.execution import ExecutionPlan, Task, TaskStatus
from models.workflow_graph import WorkflowGraph, WorkflowNode, NodePriority
from .dependency_resolver import DependencyResolver

class ExecutionPlanner:
    def __init__(self, dependency_resolver: Optional[DependencyResolver] = None):
        self.resolver = dependency_resolver or DependencyResolver()

    def create_plan(
        self,
        feature_name: str,
        project_name: str = "default_project",
        workflow_name: str = "feature_development",
        custom_tasks: Optional[List[Task]] = None
    ) -> ExecutionPlan:
        """
        Creates a structured ExecutionPlan for a project feature requirement.
        """
        if custom_tasks:
            tasks = custom_tasks
        else:
            tasks = self._build_standard_feature_task_chain(feature_name)

        plan = ExecutionPlan(
            plan_id=str(uuid.uuid4()),
            workflow_id=workflow_name,
            tasks=tasks,
            metadata={
                "feature_name": feature_name,
                "project_name": project_name,
                "workflow_name": workflow_name,
                "task_count": len(tasks)
            }
        )
        return plan

    def build_graph(self, plan: ExecutionPlan) -> WorkflowGraph:
        """
        Converts ExecutionPlan tasks into a dependency-resolved WorkflowGraph.
        """
        return self.resolver.resolve_task_dependencies(plan.tasks)

    def _build_standard_feature_task_chain(self, feature_name: str) -> List[Task]:
        """
        Standard enterprise feature development sequence:
        Architecture -> Database -> Backend -> Frontend -> Security -> QA -> Release
        """
        t_arch = Task(
            id=str(uuid.uuid4()),
            name=f"{feature_name}_architecture",
            agent="architect-agent",
            status=TaskStatus.PENDING,
            payload={"feature": feature_name, "phase": "Architecture & Schema Design"}
        )
        t_db = Task(
            id=str(uuid.uuid4()),
            name=f"{feature_name}_database",
            agent="database-agent",
            dependencies=[t_arch.id],
            status=TaskStatus.PENDING,
            payload={"feature": feature_name, "phase": "SQL Migrations & Schema"}
        )
        t_backend = Task(
            id=str(uuid.uuid4()),
            name=f"{feature_name}_backend",
            agent="backend-agent",
            dependencies=[t_db.id],
            status=TaskStatus.PENDING,
            payload={"feature": feature_name, "phase": "ASP.NET Core / API Implementation"}
        )
        t_frontend = Task(
            id=str(uuid.uuid4()),
            name=f"{feature_name}_frontend",
            agent="frontend-agent",
            dependencies=[t_backend.id],
            status=TaskStatus.PENDING,
            payload={"feature": feature_name, "phase": "React / TypeScript UI Component"}
        )
        t_security = Task(
            id=str(uuid.uuid4()),
            name=f"{feature_name}_security",
            agent="security-agent",
            dependencies=[t_backend.id],
            status=TaskStatus.PENDING,
            payload={"feature": feature_name, "phase": "Security Audit & Vulnerability Check"}
        )
        t_qa = Task(
            id=str(uuid.uuid4()),
            name=f"{feature_name}_qa",
            agent="qa-agent",
            dependencies=[t_frontend.id, t_security.id],
            status=TaskStatus.PENDING,
            payload={"feature": feature_name, "phase": "Automated Testing & Quality Gates"}
        )
        t_release = Task(
            id=str(uuid.uuid4()),
            name=f"{feature_name}_release",
            agent="factory-orchestrator-agent",
            dependencies=[t_qa.id],
            status=TaskStatus.PENDING,
            payload={"feature": feature_name, "phase": "Release Preparation & Sign-off"}
        )

        return [t_arch, t_db, t_backend, t_frontend, t_security, t_qa, t_release]
