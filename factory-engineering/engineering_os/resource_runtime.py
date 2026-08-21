# factory-engineering/engineering_os/resource_runtime.py
"""Resource Runtime - CPU, Memory, LLM Token, Cost & Execution Manager."""

from __future__ import annotations
import time
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field


@dataclass
class ResourceLimits:
    max_cpu_percent: float = 80.0
    max_memory_mb: float = 4096.0
    max_tokens_per_minute: int = 100000
    max_ai_cost_usd: float = 500.0
    max_execution_time_sec: float = 3600.0
    max_parallelism: int = 8
    queue_limit: int = 100
    rate_limit_rps: float = 10.0
    timeout_sec: float = 300.0
    max_retries: int = 3


class ResourceManager:
    """Manages compute, token, memory, and cost budgets across the Engineering OS."""

    def __init__(self, limits: Optional[ResourceLimits] = None) -> None:
        self.limits = limits or ResourceLimits()
        self._token_usage: Dict[str, int] = {}
        self._cost_usage: Dict[str, float] = {}
        self._active_tasks: List[str] = []
        self._task_timestamps: List[float] = []

    def can_allocate(self, tokens_requested: int = 0, estimated_cost: float = 0.0) -> bool:
        if len(self._active_tasks) >= self.limits.max_parallelism:
            return False
        total_cost = sum(self._cost_usage.values()) + estimated_cost
        if total_cost > self.limits.max_ai_cost_usd:
            return False
        return True

    def allocate_task(self, task_id: str) -> bool:
        if not self.can_allocate():
            return False
        self._active_tasks.append(task_id)
        self._task_timestamps.append(time.time())
        return True

    def release_task(self, task_id: str, tokens_used: int = 0, actual_cost: float = 0.0) -> None:
        if task_id in self._active_tasks:
            self._active_tasks.remove(task_id)
        self._token_usage[task_id] = self._token_usage.get(task_id, 0) + tokens_used
        self._cost_usage[task_id] = self._cost_usage.get(task_id, 0.0) + actual_cost

    def get_total_cost(self) -> float:
        return sum(self._cost_usage.values())

    def get_total_tokens(self) -> int:
        return sum(self._token_usage.values())

    def get_status(self) -> Dict[str, Any]:
        return {
            "active_tasks_count": len(self._active_tasks),
            "max_parallelism": self.limits.max_parallelism,
            "total_tokens_used": self.get_total_tokens(),
            "total_cost_usd": self.get_total_cost(),
            "max_ai_cost_usd": self.limits.max_ai_cost_usd,
            "utilization_percent": round((len(self._active_tasks) / self.limits.max_parallelism) * 100, 2)
        }
