"""
Execution Domain Models (v1.0.0)
Defines strongly typed file snapshots, execution events, rollback plans, rollback results, and execution results.
"""

from __future__ import annotations
import hashlib
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional


@dataclass
class FileSnapshot:
    """Represents an in-memory backup snapshot of a workspace file before modification."""
    file_path: str
    original_content: str
    checksum: str = field(default_factory=str)
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def __post_init__(self) -> None:
        if not self.checksum and self.original_content is not None:
            self.checksum = hashlib.sha256(self.original_content.encode("utf-8")).hexdigest()

    def to_dict(self) -> Dict[str, Any]:
        """Serializes file snapshot to dictionary."""
        return {
            "file_path": self.file_path,
            "checksum": self.checksum,
            "timestamp": self.timestamp
        }


@dataclass
class ExecutionEvent:
    """Represents a logged execution audit event."""
    event_type: str  # PLAN_RECEIVED, PRE_CHECK_PASSED, SNAPSHOT_CAPTURED, MUTATION_APPLIED, VALIDATION_PASSED, COMMITTED, ROLLED_BACK
    details: Dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        """Serializes execution event to dictionary."""
        return {
            "event_id": self.event_id,
            "event_type": self.event_type,
            "timestamp": self.timestamp,
            "details": self.details
        }


@dataclass
class RollbackPlan:
    """Represents a rollback plan mapping target files to backup snapshots."""
    snapshot_registry_id: str
    files_to_restore: List[str] = field(default_factory=list)
    plan_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        """Serializes rollback plan to dictionary."""
        return {
            "plan_id": self.plan_id,
            "snapshot_registry_id": self.snapshot_registry_id,
            "files_to_restore": self.files_to_restore
        }


@dataclass
class RollbackResult:
    """Represents the outcome of a rollback execution."""
    success: bool
    restored_files: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes rollback result to dictionary."""
        return {
            "success": self.success,
            "restored_files_count": len(self.restored_files),
            "restored_files": self.restored_files,
            "errors": self.errors
        }


@dataclass
class ExecutionResult:
    """Master result returned by TransformationExecutor."""
    status: str  # COMMITTED, ROLLED_BACK, BLOCKED
    plan_id: str
    commit_hash: Optional[str] = None
    audit_log: List[ExecutionEvent] = field(default_factory=list)
    gate_result: Dict[str, Any] = field(default_factory=dict)
    delivery_package: Dict[str, Any] = field(default_factory=dict)
    execution_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        """Serializes execution result to dictionary."""
        return {
            "execution_id": self.execution_id,
            "status": self.status,
            "plan_id": self.plan_id,
            "commit_hash": self.commit_hash,
            "audit_log_count": len(self.audit_log),
            "gate_result": self.gate_result,
            "delivery_package": self.delivery_package
        }
