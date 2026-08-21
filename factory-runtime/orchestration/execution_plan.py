"""
Deterministic Execution Plan Model (v1.0.0)
Defines execution stages, steps, and status transitions for orchestration.
"""

from __future__ import annotations
import json
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, Any, List, Optional


class OrchestrationStage(str, Enum):
    VALIDATE = "VALIDATE"
    RESOLVE_TARGETS = "RESOLVE_TARGETS"
    BUILD_CONTRACT = "BUILD_CONTRACT"
    GENERATE_CLIENTS = "GENERATE_CLIENTS"
    GENERATE_BACKEND = "GENERATE_BACKEND"
    GENERATE_DATABASE = "GENERATE_DATABASE"
    REGISTER_ARTIFACTS = "REGISTER_ARTIFACTS"
    VERIFY = "VERIFY"
    COMMIT = "COMMIT"


class StepStatus(str, Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    SKIPPED = "SKIPPED"


@dataclass
class ExecutionStep:
    """Represents an atomic step in the orchestration execution plan."""
    stage: OrchestrationStage
    target_name: str
    status: StepStatus = StepStatus.PENDING
    duration_ms: float = 0.0
    error_message: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "duration_ms": self.duration_ms,
            "error_message": self.error_message,
            "stage": self.stage.value,
            "status": self.status.value,
            "target_name": self.target_name,
        }


@dataclass
class ExecutionPlan:
    """Deterministic, ordered plan of orchestration steps."""
    spec_name: str
    steps: List[ExecutionStep] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "spec_name": self.spec_name,
            "step_count": len(self.steps),
            "steps": [s.to_dict() for s in self.steps],
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, sort_keys=True)
