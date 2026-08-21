"""
Delivery Engine Models (v1.0.0)
Defines ProjectPlan, Epic, FeatureTask, SprintPlan, TeamAssignment, RiskRecord,
ReleasePlan, and DeliveryReport dataclasses.
"""

from __future__ import annotations
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional


@dataclass
class Epic:
    """High-level epic representing a major feature group."""
    epic_id: str
    name: str
    description: str
    business_value: str = "HIGH"  # LOW, MEDIUM, HIGH, CRITICAL
    priority: str = "HIGH"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "epic_id": self.epic_id,
            "name": self.name,
            "description": self.description,
            "business_value": self.business_value,
            "priority": self.priority
        }


@dataclass
class FeatureTask:
    """Decomposed technical task for development execution."""
    task_id: str
    title: str
    description: str
    task_type: str  # FRONTEND, BACKEND, DATABASE, AI, TESTING, DEVOPS
    dependencies: List[str] = field(default_factory=list)
    estimate: str = "MEDIUM"  # LOW, MEDIUM, HIGH, CRITICAL
    status: str = "TODO"  # TODO, IN_PROGRESS, COMPLETED, BLOCKED

    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_id": self.task_id,
            "title": self.title,
            "description": self.description,
            "task_type": self.task_type,
            "dependencies": self.dependencies,
            "estimate": self.estimate,
            "status": self.status
        }


@dataclass
class TeamAssignment:
    """Resource assignment mapping task to AI agent specialist."""
    task_title: str
    required_role: str
    assigned_agent: str
    responsibility: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_title": self.task_title,
            "required_role": self.required_role,
            "assigned_agent": self.assigned_agent,
            "responsibility": self.responsibility
        }


@dataclass
class SprintPlan:
    """Agile sprint plan specification."""
    sprint_number: int
    goal: str
    tasks: List[FeatureTask] = field(default_factory=list)
    capacity: int = 40
    duration: str = "2 Weeks"
    success_criteria: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "sprint_number": self.sprint_number,
            "goal": self.goal,
            "tasks_count": len(self.tasks),
            "capacity": self.capacity,
            "duration": self.duration,
            "success_criteria": self.success_criteria
        }


@dataclass
class RiskRecord:
    """Project risk record and mitigation strategy."""
    risk: str
    probability: str = "MEDIUM"  # LOW, MEDIUM, HIGH
    impact: str = "HIGH"  # LOW, MEDIUM, HIGH, CRITICAL
    mitigation: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "risk": self.risk,
            "probability": self.probability,
            "impact": self.impact,
            "mitigation": self.mitigation
        }


@dataclass
class ReleasePlan:
    """Release candidate specification and deployment plan."""
    version: str
    features: List[str] = field(default_factory=list)
    quality_gate: str = "PASSED (100% Tests Pass, 0 Critical Vulnerabilities)"
    deployment_plan: str = "Automated Blue-Green Deployment via Kubernetes & Helm"
    rollback_plan: str = "Instant Traffic Reversion to Previous Active Replica Set"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "version": self.version,
            "features_count": len(self.features),
            "quality_gate": self.quality_gate,
            "deployment_plan": self.deployment_plan,
            "rollback_plan": self.rollback_plan
        }


@dataclass
class ProjectPlan:
    """Master Project Plan emitted by AutonomousProjectPlanner."""
    project_name: str
    vision: str
    objectives: List[str] = field(default_factory=list)
    epics: List[Epic] = field(default_factory=list)
    phases: List[Dict[str, str]] = field(default_factory=list)
    milestones: List[str] = field(default_factory=list)
    timeline: str = "4 Sprints (8 Weeks)"
    risks: List[RiskRecord] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "project_name": self.project_name,
            "vision": self.vision,
            "epics_count": len(self.epics),
            "milestones": self.milestones,
            "timeline": self.timeline,
            "risks_count": len(self.risks)
        }


@dataclass
class DeliveryReport:
    """Master Delivery Report compiling project plan, sprints, assignments, and release status."""
    project_plan: ProjectPlan
    sprints: List[SprintPlan] = field(default_factory=list)
    tasks: List[FeatureTask] = field(default_factory=list)
    assignments: List[TeamAssignment] = field(default_factory=list)
    release_plan: ReleasePlan = field(default_factory=lambda: ReleasePlan(version="1.0.0"))
    quality_passed: bool = True
    generated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "project_name": self.project_plan.project_name,
            "sprints_count": len(self.sprints),
            "tasks_count": len(self.tasks),
            "assignments_count": len(self.assignments),
            "version": self.release_plan.version,
            "quality_passed": self.quality_passed,
            "generated_at": self.generated_at
        }
