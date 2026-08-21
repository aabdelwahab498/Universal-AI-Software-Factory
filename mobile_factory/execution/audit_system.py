"""
Execution Audit System (v1.0.0)
Tracks who requested change, what changed, validation results, and rollback status in thread-safe audit logs.
"""

from __future__ import annotations
import threading
from typing import Dict, Any, List
from mobile_factory.execution.models import ExecutionEvent


class TransformationAuditLog:
    """Thread-safe audit log recorder tracking execution events."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self.events: List[ExecutionEvent] = []

    def record_event(self, event_type: str, details: Dict[str, Any]) -> ExecutionEvent:
        """Appends an ExecutionEvent to log."""
        event = ExecutionEvent(event_type=event_type, details=details)
        with self._lock:
            self.events.append(event)
        return event

    def get_log(self) -> List[ExecutionEvent]:
        """Returns list of execution events."""
        with self._lock:
            return list(self.events)

    def clear(self) -> None:
        """Clears audit log."""
        with self._lock:
            self.events.clear()


class ChangeHistory:
    """Stores audit log histories per project."""

    def __init__(self) -> None:
        self._history_map: Dict[str, List[ExecutionEvent]] = {}

    def save_history(self, project_name: str, events: List[ExecutionEvent]) -> None:
        """Saves project execution events to history map."""
        if project_name not in self._history_map:
            self._history_map[project_name] = []
        self._history_map[project_name].extend(events)

    def get_history(self, project_name: str) -> List[ExecutionEvent]:
        """Retrieves execution events for project_name."""
        return self._history_map.get(project_name, [])
