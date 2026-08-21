import uuid
import datetime
from enum import Enum
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any, Optional

class TaskStatus(str, Enum):
    PENDING = "PENDING"
    AWAITING_APPROVAL = "AWAITING_APPROVAL"
    APPROVED = "APPROVED"
    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    REJECTED = "REJECTED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"

class TaskStateMachine:
    """Validates state transitions across the task lifecycle."""
    VALID_TRANSITIONS = {
        TaskStatus.PENDING: {TaskStatus.AWAITING_APPROVAL, TaskStatus.QUEUED, TaskStatus.CANCELLED, TaskStatus.RUNNING},
        TaskStatus.AWAITING_APPROVAL: {TaskStatus.APPROVED, TaskStatus.REJECTED, TaskStatus.CANCELLED},
        TaskStatus.APPROVED: {TaskStatus.QUEUED, TaskStatus.CANCELLED},
        TaskStatus.QUEUED: {TaskStatus.RUNNING, TaskStatus.CANCELLED},
        TaskStatus.RUNNING: {TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED},
        TaskStatus.COMPLETED: set(),
        TaskStatus.REJECTED: set(),
        TaskStatus.FAILED: {TaskStatus.PENDING},
        TaskStatus.CANCELLED: set(),
    }

    @classmethod
    def can_transition(cls, current: TaskStatus, target: TaskStatus) -> bool:
        allowed = cls.VALID_TRANSITIONS.get(current, set())
        return target in allowed

    @classmethod
    def validate_transition(cls, current: TaskStatus, target: TaskStatus) -> None:
        if not cls.can_transition(current, target):
            raise ValueError(f"Invalid task state transition from '{current.value}' to '{target.value}'")

class ExecutionStatus(str, Enum):
    INITIALIZING = "INITIALIZING"
    PLANNING = "PLANNING"
    READY = "READY"
    EXECUTING = "EXECUTING"
    RUNNING = "RUNNING"
    WAITING = "WAITING"
    PAUSED = "PAUSED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"

@dataclass(frozen=True)
class TenantContext:
    tenant_id: str
    subject_id: Optional[str] = None
    organization_id: Optional[str] = None

    def __post_init__(self):
        if not self.tenant_id or not isinstance(self.tenant_id, str) or not self.tenant_id.strip():
            raise ValueError("TenantContext requires a non-empty string tenant_id")
        if self.tenant_id in ("INVALID", "MALFORMED", "TNT-INVALID"):
            raise ValueError(f"Invalid tenant_id format '{self.tenant_id}'")

@dataclass
class Task:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    agent: str = "factory-orchestrator-agent"
    status: TaskStatus = TaskStatus.PENDING
    payload: Dict[str, Any] = field(default_factory=dict)
    dependencies: List[str] = field(default_factory=list)
    result: Optional[Dict[str, Any]] = None
    tenant_id: str = "TNT-DEFAULT"

    def __setattr__(self, name: str, value: Any) -> None:
        if name == "tenant_id" and hasattr(self, "tenant_id"):
            curr = getattr(self, "tenant_id")
            if curr != value and curr != "TNT-DEFAULT":
                raise ValueError(f"Task tenant_id is immutable after creation (current: '{curr}', new: '{value}')")
        super().__setattr__(name, value)

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data["status"] = self.status.value
        data["tenant_id"] = self.tenant_id
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Task":
        return cls(
            id=data.get("id", str(uuid.uuid4())),
            name=data.get("name", ""),
            agent=data.get("agent", "factory-orchestrator-agent"),
            status=TaskStatus(data.get("status", TaskStatus.PENDING.value)),
            payload=data.get("payload", {}),
            dependencies=data.get("dependencies", []),
            result=data.get("result"),
            tenant_id=data.get("tenant_id", "TNT-DEFAULT")
        )

@dataclass
class Workflow:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    version: str = "1.0.0"
    tasks: List[Task] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "version": self.version,
            "tasks": [t.to_dict() for t in self.tasks]
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Workflow":
        return cls(
            id=data.get("id", str(uuid.uuid4())),
            name=data.get("name", ""),
            version=data.get("version", "1.0.0"),
            tasks=[Task.from_dict(t) for t in data.get("tasks", [])]
        )

@dataclass
class ExecutionPlan:
    plan_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    workflow_id: str = ""
    tasks: List[Task] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "plan_id": self.plan_id,
            "workflow_id": self.workflow_id,
            "tasks": [t.to_dict() for t in self.tasks],
            "metadata": self.metadata
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ExecutionPlan":
        return cls(
            plan_id=data.get("plan_id", str(uuid.uuid4())),
            workflow_id=data.get("workflow_id", ""),
            tasks=[Task.from_dict(t) for t in data.get("tasks", [])],
            metadata=data.get("metadata", {})
        )

@dataclass
class ExecutionResult:
    execution_id: str
    status: ExecutionStatus
    results: Dict[str, Any] = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)
    duration_ms: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "execution_id": self.execution_id,
            "status": self.status.value,
            "results": self.results,
            "errors": self.errors,
            "duration_ms": self.duration_ms
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ExecutionResult":
        return cls(
            execution_id=data.get("execution_id", ""),
            status=ExecutionStatus(data.get("status", ExecutionStatus.COMPLETED.value)),
            results=data.get("results", {}),
            errors=data.get("errors", []),
            duration_ms=data.get("duration_ms", 0.0)
        )
