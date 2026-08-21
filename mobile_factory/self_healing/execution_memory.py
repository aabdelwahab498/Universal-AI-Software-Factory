"""
Migration Execution Memory Ledger (v1.0.0)
Stores and queries historical migration records to enable learning across transformation sessions.
"""

from __future__ import annotations
import uuid
import threading
from typing import Dict, Any, List, Optional
from mobile_factory.self_healing.models import MigrationHistory


class MigrationExecutionMemory:
    """Thread-safe persistent memory ledger tracking historical migration outcomes."""

    def __init__(self) -> None:
        self._history: List[MigrationHistory] = []
        self._lock = threading.RLock()

    def record_migration(
        self,
        project_name: str,
        source_arch: str,
        target_arch: str,
        executed_steps: int,
        success_rate: float,
        failures: Optional[List[str]] = None,
        healing_actions: Optional[List[Dict[str, Any]]] = None
    ) -> MigrationHistory:
        """
        Records a completed migration execution entry.

        Returns:
            MigrationHistory record.
        """
        with self._lock:
            record = MigrationHistory(
                history_id=str(uuid.uuid4()),
                project_name=project_name,
                source_architecture=source_arch,
                target_architecture=target_arch,
                executed_steps=executed_steps,
                success_rate=success_rate,
                failures=failures or [],
                healing_actions=healing_actions or []
            )
            self._history.append(record)
            return record

    def get_history_by_project(self, project_name: str) -> List[MigrationHistory]:
        """Queries historical entries for a specific project."""
        with self._lock:
            return [h for h in self._history if h.project_name == project_name]

    def get_history_by_architecture(self, source_arch: str, target_arch: str) -> List[MigrationHistory]:
        """Queries historical entries matching a source-target architecture pair."""
        with self._lock:
            return [
                h for h in self._history
                if h.source_architecture == source_arch and h.target_architecture == target_arch
            ]

    def get_average_success_rate(self, source_arch: str, target_arch: str) -> float:
        """Calculates average historical success rate for an architecture migration pathway."""
        with self._lock:
            matches = self.get_history_by_architecture(source_arch, target_arch)
            if not matches:
                return 1.0
            return sum(h.success_rate for h in matches) / len(matches)

    def get_all_records(self) -> List[MigrationHistory]:
        """Returns all recorded migration history entries."""
        with self._lock:
            return list(self._history)
