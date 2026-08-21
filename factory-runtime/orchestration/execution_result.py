"""
Orchestration Execution Result Model (v1.0.0)
Defines execution status states, verified target reports, and deterministic result serialization.
"""

from __future__ import annotations
import json
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, Any, List, Optional
from .execution_plan import ExecutionPlan


class ExecutionState(str, Enum):
    INITIALIZED = "INITIALIZED"
    VALIDATED = "VALIDATED"
    GENERATING = "GENERATING"
    VERIFYING = "VERIFYING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    ROLLED_BACK = "ROLLED_BACK"


@dataclass
class ExecutionResult:
    """Consolidated result of a full-stack orchestration run."""
    project_name: str
    state: ExecutionState
    plan: ExecutionPlan
    artifact_manifest: Dict[str, Any] = field(default_factory=dict)
    errors: List[Dict[str, Any]] = field(default_factory=list)
    verified_targets: List[str] = field(default_factory=list)
    duration_seconds: float = 0.0
    written_files: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "artifact_manifest": self.artifact_manifest,
            "duration_seconds": self.duration_seconds,
            "errors": self.errors,
            "plan": self.plan.to_dict(),
            "project_name": self.project_name,
            "state": self.state.value,
            "verified_targets": sorted(self.verified_targets),
            "written_files": sorted(self.written_files),
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, sort_keys=True)
