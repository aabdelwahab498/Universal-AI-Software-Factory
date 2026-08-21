import datetime
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any, Optional
from models.execution import TaskStatus

@dataclass
class ExecutionResult:
    task_id: str
    agent: str = "factory-orchestrator-agent"
    status: TaskStatus = TaskStatus.COMPLETED
    duration: float = 0.0
    files_changed: List[str] = field(default_factory=list)
    artifacts: List[str] = field(default_factory=list)
    logs: List[str] = field(default_factory=list)
    metrics: Dict[str, Any] = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    retry_count: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_id": self.task_id,
            "agent": self.agent,
            "status": self.status.value if isinstance(self.status, TaskStatus) else self.status,
            "duration": self.duration,
            "files_changed": self.files_changed,
            "artifacts": self.artifacts,
            "logs": self.logs,
            "metrics": self.metrics,
            "errors": self.errors,
            "warnings": self.warnings,
            "retry_count": self.retry_count
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ExecutionResult":
        s_raw = data.get("status", TaskStatus.COMPLETED.value)
        try:
            s_enum = TaskStatus(s_raw)
        except ValueError:
            s_enum = TaskStatus.COMPLETED

        return cls(
            task_id=data.get("task_id", ""),
            agent=data.get("agent", "factory-orchestrator-agent"),
            status=s_enum,
            duration=data.get("duration", 0.0),
            files_changed=data.get("files_changed", []),
            artifacts=data.get("artifacts", []),
            logs=data.get("logs", []),
            metrics=data.get("metrics", {}),
            errors=data.get("errors", []),
            warnings=data.get("warnings", []),
            retry_count=data.get("retry_count", 0)
        )
