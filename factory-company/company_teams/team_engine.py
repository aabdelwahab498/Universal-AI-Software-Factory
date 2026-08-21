# factory-company/company_teams/team_engine.py
"""Company Team Engine & Self-Organization - Team generation, task bidding, and dynamic workload balancing."""

from __future__ import annotations
import uuid
import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field


@dataclass
class VirtualTeam:
    team_id: str
    name: str
    specialization: str
    capacity_pts: int
    velocity_pts: int
    members: List[str] = field(default_factory=list)
    active_tasks: List[str] = field(default_factory=list)


@dataclass
class TaskBid:
    bid_id: str
    task_id: str
    team_id: str
    confidence_score: float
    estimated_hours: float
    bid_price_cost: float


class TeamEngine:
    """Dynamic team generation and self-organizing task bidding runtime."""

    def __init__(self) -> None:
        self._teams: Dict[str, VirtualTeam] = {}
        self._initialize_standard_teams()

    def _initialize_standard_teams(self) -> None:
        team_specs = [
            ("Backend Team", "Backend API Microservices & Databases", 40, 35),
            ("Frontend Team", "React/Next.js UI & Responsive Design", 40, 35),
            ("AI Team", "LLM Prompting, RAG & Agent Workflows", 30, 28),
            ("Database Team", "DDL Migration, Indexing & Query Tuning", 25, 22),
            ("Security Team", "DAST, Code Vulnerability & Penetration Audit", 30, 28),
            ("QA Team", "Playwright E2E & Integration Testing", 35, 30),
            ("DevOps Team", "Kubernetes, Docker & CI/CD Pipelines", 30, 28),
            ("Architecture Team", "Clean Architecture & DDD Contexts", 20, 18),
            ("UX Team", "User Personas, Wireframes & UI Tokens", 20, 18),
            ("Data Team", "Telemetry Processing & Business Analytics", 20, 18)
        ]
        for name, spec, cap, vel in team_specs:
            team_id = f"team-{name.lower().replace(' ', '-')}"
            self._teams[team_id] = VirtualTeam(
                team_id=team_id,
                name=name,
                specialization=spec,
                capacity_pts=cap,
                velocity_pts=vel
            )

    def generate_project_teams(self, complexity: str = "MEDIUM") -> List[VirtualTeam]:
        """Dynamically scales team capacity based on project complexity."""
        multiplier = 0.6 if complexity == "SMALL" else (1.0 if complexity == "MEDIUM" else 1.8)
        active_teams = []
        for team in self._teams.values():
            team.capacity_pts = max(10, int(team.capacity_pts * multiplier))
            team.velocity_pts = max(8, int(team.velocity_pts * multiplier))
            active_teams.append(team)
        return active_teams

    def submit_task_bid(self, task_id: str, task_requirements: List[str]) -> TaskBid:
        """Simulates agent/team task bidding based on capability match."""
        best_team = list(self._teams.values())[0]
        highest_score = 0.0

        for team in self._teams.values():
            score = 0.5
            if any(req.lower() in team.specialization.lower() for req in task_requirements):
                score = 0.95
            if score > highest_score:
                highest_score = score
                best_team = team

        bid = TaskBid(
            bid_id=f"bid-{uuid.uuid4().hex[:8]}",
            task_id=task_id,
            team_id=best_team.team_id,
            confidence_score=highest_score,
            estimated_hours=4.0,
            bid_price_cost=0.50
        )
        best_team.active_tasks.append(task_id)
        return bid

    def list_teams(self) -> List[VirtualTeam]:
        return list(self._teams.values())
