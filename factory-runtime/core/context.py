import uuid
import datetime
from dataclasses import dataclass, field, asdict
from typing import Dict, Any, Optional
from models.execution import ExecutionStatus

@dataclass
class RuntimeContext:
    execution_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    project_id: str = "default_project"
    workflow_id: str = "default_workflow"
    runtime_config: Dict[str, Any] = field(default_factory=dict)
    execution_state: ExecutionStatus = ExecutionStatus.INITIALIZING
    timestamps: Dict[str, str] = field(default_factory=lambda: {
        "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "updated_at": datetime.datetime.now(datetime.timezone.utc).isoformat()
    })
    metadata: Dict[str, Any] = field(default_factory=dict)

    def touch(self) -> None:
        self.timestamps["updated_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "execution_id": self.execution_id,
            "project_id": self.project_id,
            "workflow_id": self.workflow_id,
            "runtime_config": self.runtime_config,
            "execution_state": self.execution_state.value if isinstance(self.execution_state, ExecutionStatus) else self.execution_state,
            "timestamps": self.timestamps,
            "metadata": self.metadata
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "RuntimeContext":
        state_raw = data.get("execution_state", ExecutionStatus.INITIALIZING.value)
        try:
            state_enum = ExecutionStatus(state_raw)
        except ValueError:
            state_enum = ExecutionStatus.INITIALIZING

        return cls(
            execution_id=data.get("execution_id", str(uuid.uuid4())),
            project_id=data.get("project_id", "default_project"),
            workflow_id=data.get("workflow_id", "default_workflow"),
            runtime_config=data.get("runtime_config", {}),
            execution_state=state_enum,
            timestamps=data.get("timestamps", {
                "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "updated_at": datetime.datetime.now(datetime.timezone.utc).isoformat()
            }),
            metadata=data.get("metadata", {})
        )
