import uuid
import datetime
from dataclasses import dataclass, field, asdict
from typing import Dict, Any, List, Optional
from models.execution import ExecutionStatus

@dataclass
class ExecutionSession:
    execution_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    project_id: str = "default_project"
    workflow_id: str = "default_workflow"
    start_time: str = field(default_factory=lambda: datetime.datetime.now(datetime.timezone.utc).isoformat())
    end_time: Optional[str] = None
    duration: float = 0.0
    status: ExecutionStatus = ExecutionStatus.INITIALIZING
    worker_count: int = 4
    completed_tasks: int = 0
    failed_tasks: int = 0
    cancelled_tasks: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)

    def start(self) -> None:
        self.start_time = datetime.datetime.now(datetime.timezone.utc).isoformat()
        self.status = ExecutionStatus.EXECUTING

    def complete(self, status: ExecutionStatus = ExecutionStatus.COMPLETED) -> None:
        self.end_time = datetime.datetime.now(datetime.timezone.utc).isoformat()
        self.status = status
        if self.start_time:
            try:
                start_dt = datetime.datetime.fromisoformat(self.start_time)
                end_dt = datetime.datetime.fromisoformat(self.end_time)
                self.duration = (end_dt - start_dt).total_seconds()
            except Exception:
                self.duration = 0.0

    def record_task_complete(self) -> None:
        self.completed_tasks += 1

    def record_task_fail(self) -> None:
        self.failed_tasks += 1

    def record_task_cancel(self) -> None:
        self.cancelled_tasks += 1

    def to_dict(self) -> Dict[str, Any]:
        return {
            "execution_id": self.execution_id,
            "project_id": self.project_id,
            "workflow_id": self.workflow_id,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "duration": self.duration,
            "status": self.status.value if isinstance(self.status, ExecutionStatus) else self.status,
            "worker_count": self.worker_count,
            "completed_tasks": self.completed_tasks,
            "failed_tasks": self.failed_tasks,
            "cancelled_tasks": self.cancelled_tasks,
            "metadata": self.metadata
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ExecutionSession":
        s_raw = data.get("status", ExecutionStatus.INITIALIZING.value)
        try:
            s_enum = ExecutionStatus(s_raw)
        except ValueError:
            s_enum = ExecutionStatus.INITIALIZING

        return cls(
            execution_id=data.get("execution_id", str(uuid.uuid4())),
            project_id=data.get("project_id", "default_project"),
            workflow_id=data.get("workflow_id", "default_workflow"),
            start_time=data.get("start_time", datetime.datetime.now(datetime.timezone.utc).isoformat()),
            end_time=data.get("end_time"),
            duration=data.get("duration", 0.0),
            status=s_enum,
            worker_count=data.get("worker_count", 4),
            completed_tasks=data.get("completed_tasks", 0),
            failed_tasks=data.get("failed_tasks", 0),
            cancelled_tasks=data.get("cancelled_tasks", 0),
            metadata=data.get("metadata", {})
        )
