"""
Mobile Factory Execution Context (v1.0.0)
Thread-safe session context preserving state, diagnostics, execution mode, and performance metrics across factory pipelines.
"""

from __future__ import annotations
import uuid
import threading
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any, Optional, List
from mobile_factory.core.config import FactoryConfiguration
from mobile_factory.core.enums import ExecutionMode
from mobile_factory.core.logging import ILogger, NullLogger


@dataclass
class ExecutionContext:
    """Thread-safe session context maintaining execution state, mode, diagnostics, and metrics."""

    session_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    mode: ExecutionMode = ExecutionMode.DEVELOPMENT
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    workspace_root: Optional[Path] = None
    configuration: FactoryConfiguration = field(default_factory=FactoryConfiguration)
    logger: ILogger = field(default_factory=NullLogger)
    metadata: Dict[str, Any] = field(default_factory=dict)
    diagnostics: List[str] = field(default_factory=list)
    stage_history: List[Dict[str, Any]] = field(default_factory=list)
    metrics: Dict[str, Any] = field(default_factory=dict)
    _lock: threading.RLock = field(default_factory=threading.RLock, repr=False, compare=False)

    def add_diagnostic(self, message: str) -> None:
        """Appends a thread-safe diagnostic record to the session context."""
        with self._lock:
            timestamp = datetime.now(timezone.utc).isoformat()
            diag_str = f"[{timestamp}] {message}"
            self.diagnostics.append(diag_str)
            self.logger.debug(message)

    def record_stage(self, stage_name: str, status: str) -> None:
        """Thread-safely records a completed pipeline stage execution."""
        with self._lock:
            self.stage_history.append({
                "stage": stage_name,
                "status": status,
                "timestamp": datetime.now(timezone.utc).isoformat()
            })
            self.logger.info(f"Stage '{stage_name}' completed with status '{status}'.")

    def set_metric(self, key: str, value: Any) -> None:
        """Thread-safely records a execution metric."""
        with self._lock:
            self.metrics[key] = value

    def to_dict(self) -> Dict[str, Any]:
        """Serializes session context to a dictionary payload."""
        with self._lock:
            return {
                "session_id": self.session_id,
                "mode": self.mode.value,
                "created_at": self.created_at.isoformat(),
                "workspace_root": str(self.workspace_root) if self.workspace_root else None,
                "diagnostics_count": len(self.diagnostics),
                "stages_completed": len(self.stage_history),
                "metrics": self.metrics
            }
