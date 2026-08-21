import uuid
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

@dataclass
class MilestoneTask:
    task_id: str
    title: str
    status: str = "PENDING"  # PENDING, IN_PROGRESS, COMPLETED, FAILED
    dependencies: List[str] = field(default_factory=list)

@dataclass
class Epic:
    epic_id: str
    title: str
    features: List[str] = field(default_factory=list)

@dataclass
class Milestone:
    milestone_id: str
    title: str
    epics: List[Epic] = field(default_factory=list)
    tasks: Dict[str, MilestoneTask] = field(default_factory=dict)
    quality_gates_passed: bool = False

class MilestoneManager:
    """
    Manages project milestones, Epics, Features, Tasks, task dependencies, and Quality Gate verification.
    """
    def __init__(self):
        self._milestones: Dict[str, Milestone] = {}

    def create_milestone(self, title: str) -> Milestone:
        m_id = f"ms_{uuid.uuid4().hex[:8]}"
        ms = Milestone(milestone_id=m_id, title=title)
        self._milestones[m_id] = ms
        return ms

    def add_task(self, milestone_id: str, title: str, dependencies: Optional[List[str]] = None) -> MilestoneTask:
        ms = self._milestones.get(milestone_id)
        if not ms:
            raise ValueError(f"Milestone '{milestone_id}' not found")

        t_id = f"tsk_{uuid.uuid4().hex[:8]}"
        task = MilestoneTask(task_id=t_id, title=title, dependencies=dependencies or [])
        ms.tasks[t_id] = task
        return task

    def update_task_status(self, milestone_id: str, task_id: str, status: str) -> bool:
        ms = self._milestones.get(milestone_id)
        if ms and task_id in ms.tasks:
            ms.tasks[task_id].status = status
            self._evaluate_quality_gates(ms)
            return True
        return False

    def _evaluate_quality_gates(self, milestone: Milestone) -> None:
        if milestone.tasks and all(t.status == "COMPLETED" for t in milestone.tasks.values()):
            milestone.quality_gates_passed = True

    def get_progress(self, milestone_id: str) -> float:
        ms = self._milestones.get(milestone_id)
        if not ms or not ms.tasks:
            return 0.0
        completed = sum(1 for t in ms.tasks.values() if t.status == "COMPLETED")
        return round((completed / len(ms.tasks)) * 100.0, 2)
