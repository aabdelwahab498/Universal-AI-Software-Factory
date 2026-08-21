"""
Self-Healing & Autonomous Execution Domain Models (v1.0.0)
Defines HealingAction, RefactoringFeedback, ExecutedMigrationResult, and MigrationHistory dataclasses.
"""

from __future__ import annotations
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional


@dataclass
class HealingAction:
    """Represents an autonomous recovery action taken to resolve a post-execution validation failure."""
    action_type: str  # ADD_IMPORT, UPDATE_DEPENDENCY, REGENERATE_FILE, REVERT_CHANGE, REPLAN_STEP
    target_file: str
    reason: str
    success: bool = True
    action_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Serializes healing action to dictionary."""
        return {
            "action_id": self.action_id,
            "action_type": self.action_type,
            "target_file": self.target_file,
            "reason": self.reason,
            "success": self.success,
            "timestamp": self.timestamp
        }


@dataclass
class RefactoringFeedback:
    """Represents a feedback learning payload summarizing transformation success and improvement areas."""
    migration_type: str
    success: bool
    failure_reason: str = ""
    recommended_improvement: str = ""
    feedback_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Serializes refactoring feedback to dictionary."""
        return {
            "feedback_id": self.feedback_id,
            "migration_type": self.migration_type,
            "success": self.success,
            "failure_reason": self.failure_reason,
            "recommended_improvement": self.recommended_improvement,
            "timestamp": self.timestamp
        }


@dataclass
class ExecutedMigrationResult:
    """Master result summarizing autonomous migration execution, self-healing, and rollback status."""
    migration_id: str
    status: str  # COMPLETED, HEALED, ROLLED_BACK, FAILED
    completed_steps: int = 0
    failed_steps: int = 0
    healing_attempts: int = 0
    rollback_triggered: bool = False
    confidence_score: float = 1.0
    healing_actions: List[HealingAction] = field(default_factory=list)
    applied_files: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Serializes executed migration result to dictionary."""
        return {
            "migration_id": self.migration_id,
            "status": self.status,
            "completed_steps": self.completed_steps,
            "failed_steps": self.failed_steps,
            "healing_attempts": self.healing_attempts,
            "rollback_triggered": self.rollback_triggered,
            "confidence_score": round(self.confidence_score, 4),
            "healing_actions": [h.to_dict() for h in self.healing_actions],
            "applied_files_count": len(self.applied_files),
            "applied_files": self.applied_files,
            "errors": self.errors,
            "timestamp": self.timestamp
        }


@dataclass
class MigrationHistory:
    """Represents a historical migration ledger entry stored in MigrationExecutionMemory."""
    history_id: str
    project_name: str
    source_architecture: str
    target_architecture: str
    executed_steps: int
    success_rate: float
    failures: List[str] = field(default_factory=list)
    healing_actions: List[Dict[str, Any]] = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Serializes migration history record to dictionary."""
        return {
            "history_id": self.history_id,
            "project_name": self.project_name,
            "source_architecture": self.source_architecture,
            "target_architecture": self.target_architecture,
            "executed_steps": self.executed_steps,
            "success_rate": round(self.success_rate, 4),
            "failures_count": len(self.failures),
            "failures": self.failures,
            "healing_actions_count": len(self.healing_actions),
            "healing_actions": self.healing_actions,
            "timestamp": self.timestamp
        }
