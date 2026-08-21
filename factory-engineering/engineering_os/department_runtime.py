# factory-engineering/engineering_os/department_runtime.py
"""Department Runtime - 12 first-class runtime department services with queues, schedulers, and capacity."""

from __future__ import annotations
from enum import Enum
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field


class DepartmentType(Enum):
    EXECUTIVE = "Executive"
    PRODUCT = "Product"
    ARCHITECTURE = "Architecture"
    BACKEND = "Backend"
    FRONTEND = "Frontend"
    AI = "AI"
    DATABASE = "Database"
    QA = "QA"
    SECURITY = "Security"
    DEVOPS = "DevOps"
    DOCUMENTATION = "Documentation"
    SUPPORT = "Support"


@dataclass
class DepartmentService:
    dept_type: DepartmentType
    name: str
    capacity: int = 10
    queue: List[Dict[str, Any]] = field(default_factory=list)
    worker_agent_ids: List[str] = field(default_factory=list)
    metrics: Dict[str, Any] = field(default_factory=dict)

    def enqueue_task(self, task: Dict[str, Any]) -> bool:
        if len(self.queue) >= self.capacity * 5:
            return False
        self.queue.append(task)
        return True

    def pop_next_task(self) -> Optional[Dict[str, Any]]:
        if self.queue:
            return self.queue.pop(0)
        return None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "dept_type": self.dept_type.value,
            "name": self.name,
            "capacity": self.capacity,
            "worker_count": len(self.worker_agent_ids),
            "queue_depth": len(self.queue),
            "metrics": self.metrics
        }


class DepartmentRuntime:
    """Manages all department runtime services within an organization."""

    def __init__(self) -> None:
        self._departments: Dict[str, DepartmentService] = {}
        self._initialize_standard_departments()

    def _initialize_standard_departments(self) -> None:
        for dept in DepartmentType:
            key = dept.value.lower()
            self._departments[key] = DepartmentService(dept_type=dept, name=dept.value)

    def register_custom_department(self, dept_name: str, capacity: int = 10) -> DepartmentService:
        key = dept_name.lower()
        if key not in self._departments:
            # Pluggable extension fallback
            self._departments[key] = DepartmentService(dept_type=DepartmentType.SUPPORT, name=dept_name, capacity=capacity)
        return self._departments[key]

    def get_department(self, dept_name: str) -> Optional[DepartmentService]:
        return self._departments.get(dept_name.lower())

    def list_departments(self) -> List[DepartmentService]:
        return list(self._departments.values())

    def assign_agent_to_department(self, agent_id: str, dept_name: str) -> bool:
        dept = self.get_department(dept_name)
        if not dept:
            return False
        if agent_id not in dept.worker_agent_ids:
            dept.worker_agent_ids.append(agent_id)
        return True
