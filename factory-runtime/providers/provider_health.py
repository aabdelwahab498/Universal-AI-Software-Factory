import time
import datetime
from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

class ProviderHealthState(str, Enum):
    ALIVE = "ALIVE"
    UNAVAILABLE = "UNAVAILABLE"
    DEGRADED = "DEGRADED"
    MAINTENANCE = "MAINTENANCE"
    DISABLED = "DISABLED"

@dataclass
class HealthMetrics:
    total_requests: int = 0
    failed_requests: int = 0
    total_tokens: int = 0
    latencies: List[float] = field(default_factory=list)
    state: ProviderHealthState = ProviderHealthState.ALIVE
    last_check: str = field(default_factory=lambda: datetime.datetime.now(datetime.timezone.utc).isoformat())

    @property
    def error_rate(self) -> float:
        if self.total_requests == 0:
            return 0.0
        return (self.failed_requests / self.total_requests) * 100.0

    @property
    def availability_percent(self) -> float:
        return max(0.0, 100.0 - self.error_rate)

    @property
    def average_latency(self) -> float:
        if not self.latencies:
            return 0.0
        return sum(self.latencies) / len(self.latencies)


class ProviderHealthMonitor:
    def __init__(self):
        self._metrics: Dict[str, HealthMetrics] = {}

    def get_metrics(self, provider_id: str) -> HealthMetrics:
        if provider_id not in self._metrics:
            self._metrics[provider_id] = HealthMetrics()
        return self._metrics[provider_id]

    def record_success(self, provider_id: str, latency: float = 0.0, tokens: int = 0) -> None:
        m = self.get_metrics(provider_id)
        m.total_requests += 1
        m.total_tokens += tokens
        if latency > 0:
            m.latencies.append(latency)
        
        # Evaluate state
        if m.error_rate > 50.0:
            m.state = ProviderHealthState.DEGRADED
        else:
            m.state = ProviderHealthState.ALIVE
        m.last_check = datetime.datetime.now(datetime.timezone.utc).isoformat()

    def record_failure(self, provider_id: str, latency: float = 0.0) -> None:
        m = self.get_metrics(provider_id)
        m.total_requests += 1
        m.failed_requests += 1
        if latency > 0:
            m.latencies.append(latency)

        if m.error_rate >= 80.0:
            m.state = ProviderHealthState.UNAVAILABLE
        elif m.error_rate > 30.0:
            m.state = ProviderHealthState.DEGRADED
        m.last_check = datetime.datetime.now(datetime.timezone.utc).isoformat()

    def set_state(self, provider_id: str, state: ProviderHealthState) -> None:
        m = self.get_metrics(provider_id)
        m.state = state
        m.last_check = datetime.datetime.now(datetime.timezone.utc).isoformat()

    def get_health_summary(self, provider_id: str) -> Dict[str, Any]:
        m = self.get_metrics(provider_id)
        return {
            "provider_id": provider_id,
            "state": m.state.value if isinstance(m.state, ProviderHealthState) else m.state,
            "availability_percent": round(m.availability_percent, 2),
            "error_rate_percent": round(m.error_rate, 2),
            "average_latency_ms": round(m.average_latency * 1000, 2),
            "total_requests": m.total_requests,
            "failed_requests": m.failed_requests,
            "total_tokens": m.total_tokens,
            "last_check": m.last_check
        }
