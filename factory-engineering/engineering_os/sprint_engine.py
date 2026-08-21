# factory-engineering/engineering_os/sprint_engine.py
"""Sprint Engine - Agile backlog, sprint execution, burndown, velocity, and retrospectives."""

from __future__ import annotations
import uuid
import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field


@dataclass
class BacklogItem:
    item_id: str
    title: str
    item_type: str  # Epic, Feature, Story, Task
    story_points: int = 3
    status: str = "BACKLOG"  # BACKLOG, IN_SPRINT, IN_PROGRESS, REVIEW, DONE
    assigned_agent_id: Optional[str] = None
    epic_id: Optional[str] = None


@dataclass
class Sprint:
    sprint_id: str
    name: str
    start_time: float
    end_time: float
    capacity_points: int = 30
    committed_points: int = 0
    completed_points: int = 0
    items: List[BacklogItem] = field(default_factory=list)
    retrospective_notes: List[str] = field(default_factory=list)
    status: str = "PLANNED"  # PLANNED, ACTIVE, COMPLETED


class SprintEngine:
    """Agile Sprint execution and backlog management engine."""

    def __init__(self) -> None:
        self._backlog: Dict[str, BacklogItem] = {}
        self._sprints: Dict[str, Sprint] = {}
        self._completed_sprints: List[Sprint] = []

    def create_backlog_item(self, title: str, item_type: str = "Story", story_points: int = 3, epic_id: Optional[str] = None) -> BacklogItem:
        item_id = f"item-{uuid.uuid4().hex[:8]}"
        item = BacklogItem(
            item_id=item_id,
            title=title,
            item_type=item_type,
            story_points=story_points,
            epic_id=epic_id
        )
        self._backlog[item_id] = item
        return item

    def create_sprint(self, name: str, duration_days: int = 14, capacity_points: int = 30) -> Sprint:
        sprint_id = f"sprint-{uuid.uuid4().hex[:8]}"
        now = time.time()
        sprint = Sprint(
            sprint_id=sprint_id,
            name=name,
            start_time=now,
            end_time=now + (duration_days * 86400),
            capacity_points=capacity_points
        )
        self._sprints[sprint_id] = sprint
        return sprint

    def add_to_sprint(self, sprint_id: str, item_id: str) -> bool:
        sprint = self._sprints.get(sprint_id)
        item = self._backlog.get(item_id)
        if not sprint or not item:
            return False
        item.status = "IN_SPRINT"
        sprint.items.append(item)
        sprint.committed_points += item.story_points
        return True

    def start_sprint(self, sprint_id: str) -> bool:
        sprint = self._sprints.get(sprint_id)
        if not sprint:
            return False
        sprint.status = "ACTIVE"
        return True

    def complete_item(self, sprint_id: str, item_id: str) -> bool:
        sprint = self._sprints.get(sprint_id)
        if not sprint:
            return False
        for item in sprint.items:
            if item.item_id == item_id:
                item.status = "DONE"
                sprint.completed_points += item.story_points
                return True
        return False

    def finish_sprint(self, sprint_id: str, retro_notes: Optional[List[str]] = None) -> Dict[str, Any]:
        sprint = self._sprints.get(sprint_id)
        if not sprint:
            return {}
        sprint.status = "COMPLETED"
        if retro_notes:
            sprint.retrospective_notes.extend(retro_notes)
        self._completed_sprints.append(sprint)

        return {
            "sprint_id": sprint.sprint_id,
            "name": sprint.name,
            "committed_points": sprint.committed_points,
            "completed_points": sprint.completed_points,
            "velocity": sprint.completed_points,
            "completion_rate": round((sprint.completed_points / max(1, sprint.committed_points)) * 100, 1)
        }

    def calculate_average_velocity(self) -> float:
        if not self._completed_sprints:
            return 25.0
        total = sum(s.completed_points for s in self._completed_sprints)
        return round(total / len(self._completed_sprints), 1)
