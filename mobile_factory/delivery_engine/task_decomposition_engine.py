"""
Task Decomposition Engine (v1.0.0)
Breaks high-level features and epics down into specific technical tasks across Frontend, Backend,
Database, AI, Testing, and DevOps layers.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.delivery_engine.models import FeatureTask, Epic


class TaskDecompositionEngine:
    """
    Autonomous technical task decomposition engine.
    """

    def decompose_epics(self, epics: List[Epic], project_name: str) -> List[FeatureTask]:
        """
        Decomposes epics into technical tasks across layer categories.

        Returns:
            List of FeatureTask objects.
        """
        tasks: List[FeatureTask] = []
        task_counter = 101

        for epic in epics:
            ename = epic.name.lower()

            if "foundation" in ename or "authentication" in ename:
                tasks.extend([
                    FeatureTask(
                        task_id=f"TASK-{task_counter}",
                        title="Design Relational Schema DDL & Migrations",
                        description="Write PostgreSQL tables, foreign key constraints, and EF Core migrations.",
                        task_type="DATABASE",
                        dependencies=[],
                        estimate="MEDIUM",
                        status="COMPLETED"
                    ),
                    FeatureTask(
                        task_id=f"TASK-{task_counter+1}",
                        title="Implement OAuth2 & JWT Authentication API",
                        description="Build ASP.NET Core auth endpoints, token validation, and password hashing.",
                        task_type="BACKEND",
                        dependencies=[f"TASK-{task_counter}"],
                        estimate="MEDIUM",
                        status="COMPLETED"
                    ),
                    FeatureTask(
                        task_id=f"TASK-{task_counter+2}",
                        title="Configure Docker Compose & Environment Config",
                        description="Write multi-stage Dockerfiles and compose file for local & CI environments.",
                        task_type="DEVOPS",
                        dependencies=[],
                        estimate="LOW",
                        status="COMPLETED"
                    )
                ])
                task_counter += 3

            elif "core" in ename or "domain" in ename:
                tasks.extend([
                    FeatureTask(
                        task_id=f"TASK-{task_counter}",
                        title="Build Domain Entities & Repository Interfaces",
                        description="Implement Clean Architecture domain entities, value objects, and repo interfaces.",
                        task_type="BACKEND",
                        dependencies=[f"TASK-101"],
                        estimate="MEDIUM",
                        status="COMPLETED"
                    ),
                    FeatureTask(
                        task_id=f"TASK-{task_counter+1}",
                        title="Implement CQRS Application Handlers & REST Controllers",
                        description="Build MediatR Command/Query handlers and ASP.NET WebAPI controllers.",
                        task_type="BACKEND",
                        dependencies=[f"TASK-{task_counter}"],
                        estimate="HIGH",
                        status="COMPLETED"
                    )
                ])
                task_counter += 2

            elif "user interface" in ename or "frontend" in ename or "mobile" in ename:
                tasks.extend([
                    FeatureTask(
                        task_id=f"TASK-{task_counter}",
                        title="Implement Flutter Clean Architecture Mobile Screens",
                        description="Build Flutter Cubits, GoRouter navigation, and Dio HTTP client screens.",
                        task_type="FRONTEND",
                        dependencies=[f"TASK-104"],
                        estimate="HIGH",
                        status="COMPLETED"
                    ),
                    FeatureTask(
                        task_id=f"TASK-{task_counter+1}",
                        title="Implement React + TypeScript Admin Web Dashboard",
                        description="Build React components, AuthContext, Axios API client, and Pages.",
                        task_type="FRONTEND",
                        dependencies=[f"TASK-104"],
                        estimate="HIGH",
                        status="COMPLETED"
                    )
                ])
                task_counter += 2

            elif "ai" in ename or "intelligence" in ename:
                tasks.extend([
                    FeatureTask(
                        task_id=f"TASK-{task_counter}",
                        title="Implement FastAPI AI Prompt Execution Router",
                        description="Build Python FastAPI async endpoints for LLM prompt inference and RAG search.",
                        task_type="AI",
                        dependencies=[f"TASK-101"],
                        estimate="HIGH",
                        status="COMPLETED"
                    ),
                    FeatureTask(
                        task_id=f"TASK-{task_counter+1}",
                        title="Configure Automated Test Gates & Verification Engine",
                        description="Build unit, integration, and contract test suites for verification pipeline.",
                        task_type="TESTING",
                        dependencies=[f"TASK-{task_counter}"],
                        estimate="MEDIUM",
                        status="COMPLETED"
                    )
                ])
                task_counter += 2

        return tasks
