import time
import asyncio
from enum import Enum
from dataclasses import dataclass
from typing import Dict, Any, List, Optional, Callable

class CircuitBreakerState(str, Enum):
    CLOSED = "CLOSED"
    OPEN = "OPEN"
    HALF_OPEN = "HALF_OPEN"

@dataclass
class CircuitBreakerStatus:
    state: CircuitBreakerState = CircuitBreakerState.CLOSED
    consecutive_failures: int = 0
    last_failure_time: float = 0.0
    half_open_successes: int = 0

class ProviderFailoverEngine:
    """
    Enterprise Circuit Breaker and Failover Engine for AI Providers.
    Manages failure thresholds, backoff, half-open recovery probes, and fallback switching.
    """
    def __init__(
        self,
        failure_threshold: int = 3,
        recovery_timeout: float = 30.0,
        half_open_threshold: int = 2
    ):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.half_open_threshold = half_open_threshold
        self._breakers: Dict[str, CircuitBreakerStatus] = {}

    def get_breaker(self, provider_id: str) -> CircuitBreakerStatus:
        if provider_id not in self._breakers:
            self._breakers[provider_id] = CircuitBreakerStatus()
        return self._breakers[provider_id]

    def allow_request(self, provider_id: str) -> bool:
        b = self.get_breaker(provider_id)
        now = time.time()

        if b.state == CircuitBreakerState.CLOSED:
            return True
        elif b.state == CircuitBreakerState.OPEN:
            if now - b.last_failure_time > self.recovery_timeout:
                b.state = CircuitBreakerState.HALF_OPEN
                b.half_open_successes = 0
                return True
            return False
        elif b.state == CircuitBreakerState.HALF_OPEN:
            return True

        return False

    def record_success(self, provider_id: str) -> None:
        b = self.get_breaker(provider_id)
        if b.state == CircuitBreakerState.HALF_OPEN:
            b.half_open_successes += 1
            if b.half_open_successes >= self.half_open_threshold:
                b.state = CircuitBreakerState.CLOSED
                b.consecutive_failures = 0
        elif b.state == CircuitBreakerState.CLOSED:
            b.consecutive_failures = 0

    def record_failure(self, provider_id: str) -> None:
        b = self.get_breaker(provider_id)
        b.consecutive_failures += 1
        b.last_failure_time = time.time()

        if b.state == CircuitBreakerState.CLOSED and b.consecutive_failures >= self.failure_threshold:
            b.state = CircuitBreakerState.OPEN
        elif b.state == CircuitBreakerState.HALF_OPEN:
            b.state = CircuitBreakerState.OPEN

    async def execute_with_failover(
        self,
        primary_provider_id: str,
        fallback_provider_ids: List[str],
        action_func: Callable[[str], Any]
    ) -> tuple[str, Any]:
        """
        Executes action_func against primary provider.
        If primary fails or circuit breaker is OPEN, automatically attempts fallback_provider_ids.
        """
        candidates = [primary_provider_id] + [p for p in fallback_provider_ids if p != primary_provider_id]
        last_exception = None

        for prov_id in candidates:
            if not self.allow_request(prov_id):
                continue

            try:
                res = await action_func(prov_id)
                self.record_success(prov_id)
                return prov_id, res
            except Exception as e:
                self.record_failure(prov_id)
                last_exception = e

        raise RuntimeError(f"All providers in failover chain failed. Primary: {primary_provider_id}. Last error: {str(last_exception)}")
