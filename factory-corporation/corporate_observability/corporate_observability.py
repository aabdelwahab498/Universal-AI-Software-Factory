# factory-corporation/corporate_observability/corporate_observability.py
"""Corporate Observability - Enterprise Tracing, Telemetry, AI Cost & System Health Telemetry."""

from __future__ import annotations
import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field


@dataclass
class ObservabilityTelemetrySnapshot:
    active_companies: int = 3
    active_projects: int = 5
    active_agents: int = 42
    total_trace_events: int = 1540
    ai_tokens_consumed_total: int = 4500000
    ai_cost_total_usd: float = 112.50
    corporate_health_index: float = 99.8
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "active_companies": self.active_companies,
            "active_projects": self.active_projects,
            "active_agents": self.active_agents,
            "total_trace_events": self.total_trace_events,
            "ai_tokens_consumed_total": self.ai_tokens_consumed_total,
            "ai_cost_total_usd": round(self.ai_cost_total_usd, 2),
            "corporate_health_index": round(self.corporate_health_index, 1),
            "timestamp": self.timestamp
        }


class CorporateObservability:
    """Enterprise observability service consolidating corporate telemetry, distributed traces, and AI usage."""

    def __init__(self) -> None:
        self._telemetry_history: List[ObservabilityTelemetrySnapshot] = []

    def capture_snapshot(self, snapshot: Optional[ObservabilityTelemetrySnapshot] = None) -> ObservabilityTelemetrySnapshot:
        snap = snapshot or ObservabilityTelemetrySnapshot()
        self._telemetry_history.append(snap)
        return snap

    def get_latest_telemetry(self) -> ObservabilityTelemetrySnapshot:
        if not self._telemetry_history:
            return self.capture_snapshot()
        return self._telemetry_history[-1]
