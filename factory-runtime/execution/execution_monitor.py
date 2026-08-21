import datetime
from typing import Dict, Any, List, Optional

class ExecutionMonitor:
    def __init__(self):
        self.running_tasks: int = 0
        self.queued_tasks: int = 0
        self.completed_tasks: int = 0
        self.failed_tasks: int = 0
        self.retrying_tasks: int = 0
        self.active_workers: int = 0
        self._durations: List[float] = []

    def record_task_start(self) -> None:
        self.running_tasks += 1
        if self.queued_tasks > 0:
            self.queued_tasks -= 1

    def record_task_complete(self, duration: float = 0.0) -> None:
        if self.running_tasks > 0:
            self.running_tasks -= 1
        self.completed_tasks += 1
        if duration > 0:
            self._durations.append(duration)

    def record_task_fail(self, duration: float = 0.0) -> None:
        if self.running_tasks > 0:
            self.running_tasks -= 1
        self.failed_tasks += 1
        if duration > 0:
            self._durations.append(duration)

    def record_task_retry(self) -> None:
        self.retrying_tasks += 1

    @property
    def average_duration(self) -> float:
        if not self._durations:
            return 0.0
        return sum(self._durations) / len(self._durations)

    @property
    def success_rate(self) -> float:
        total = self.completed_tasks + self.failed_tasks
        if total == 0:
            return 100.0
        return (self.completed_tasks / total) * 100.0

    def get_metrics_summary(self) -> Dict[str, Any]:
        return {
            "running_tasks": self.running_tasks,
            "queued_tasks": self.queued_tasks,
            "completed_tasks": self.completed_tasks,
            "failed_tasks": self.failed_tasks,
            "retrying_tasks": self.retrying_tasks,
            "active_workers": self.active_workers,
            "average_duration_seconds": round(self.average_duration, 3),
            "success_rate_percent": round(self.success_rate, 2),
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
        }
