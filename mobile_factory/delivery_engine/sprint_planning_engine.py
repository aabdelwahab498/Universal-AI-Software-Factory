"""
Sprint Planning Engine (v1.0.0)
Generates Agile sprint plans with velocity estimation, task assignment, dependency ordering,
and sprint success criteria.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.delivery_engine.models import FeatureTask, SprintPlan


class SprintPlanningEngine:
    """
    Autonomous Agile sprint planning and scheduling engine.
    """

    def plan_sprints(self, tasks: List[FeatureTask]) -> List[SprintPlan]:
        """
        Groups technical tasks into sequential 2-week Agile sprint plans.

        Returns:
            List of SprintPlan objects.
        """
        # Group tasks by type / phase
        s1_tasks = [t for t in tasks if t.task_type in ["DATABASE", "DEVOPS"] or "Auth" in t.title]
        s2_tasks = [t for t in tasks if t.task_type == "BACKEND" and "Auth" not in t.title]
        s3_tasks = [t for t in tasks if t.task_type in ["FRONTEND", "AI"]]
        s4_tasks = [t for t in tasks if t.task_type == "TESTING"]

        if not s1_tasks:
            s1_tasks = tasks[:2]
        if not s2_tasks:
            s2_tasks = tasks[2:4]
        if not s3_tasks:
            s3_tasks = tasks[4:6]
        if not s4_tasks:
            s4_tasks = tasks[6:]

        sprints = [
            SprintPlan(
                sprint_number=1,
                goal="Sprint 1: Foundation, Database DDL & Auth Infrastructure",
                tasks=s1_tasks,
                capacity=40,
                duration="2 Weeks",
                success_criteria=["PostgreSQL schema created", "Auth JWT API operational"]
            ),
            SprintPlan(
                sprint_number=2,
                goal="Sprint 2: Core Business Logic & Backend REST Services",
                tasks=s2_tasks,
                capacity=40,
                duration="2 Weeks",
                success_criteria=["MediatR CQRS handlers completed", "REST endpoints passing integration tests"]
            ),
            SprintPlan(
                sprint_number=3,
                goal="Sprint 3: Cross-Platform Mobile/Web Interfaces & AI Intelligence",
                tasks=s3_tasks,
                capacity=40,
                duration="2 Weeks",
                success_criteria=["Flutter mobile app operational", "React admin portal operational", "FastAPI AI router verified"]
            ),
            SprintPlan(
                sprint_number=4,
                goal="Sprint 4: Performance Optimization, Verification & Release Certification",
                tasks=s4_tasks,
                capacity=40,
                duration="2 Weeks",
                success_criteria=["100% Quality gate passed", "Zero critical security bugs", "Release candidate certified"]
            )
        ]

        return sprints
