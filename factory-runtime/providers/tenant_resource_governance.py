# factory-runtime/providers/tenant_resource_governance.py
"""
Tenant Resource Governance (v0.19.1 Step 4.5.2.3).
Provides thread-safe, atomic request rate limiting, execution quota enforcement,
concurrency reservation management, and provider usage tracking per tenant.
Enforces strict domain boundary: NO QUOTA -> NO RESOURCE CONSUMPTION.
"""

from __future__ import annotations
import time
import threading
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field


@dataclass
class TenantQuotaConfig:
    """Configuration constraints for a tenant's resource quota."""
    requests_per_window: int = 60
    window_seconds: float = 60.0
    executions_per_window: int = 100
    max_concurrent_executions: int = 10


@dataclass
class TenantUsageState:
    """Runtime usage state for a single tenant."""
    request_timestamps: List[float] = field(default_factory=list)
    execution_timestamps: List[float] = field(default_factory=list)
    active_executions: int = 0
    total_requests: int = 0
    total_executions: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    estimated_cost_usd: float = 0.0


class TenantResourceGovernance:
    """
    Canonical tenant resource governance engine.
    Thread-safe, atomic enforcement of request rates, execution quotas,
    concurrency limits, and provider usage attribution per tenant.
    """

    _instance: Optional["TenantResourceGovernance"] = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self._configs: Dict[str, TenantQuotaConfig] = {}
        self._states: Dict[str, TenantUsageState] = {}

    @classmethod
    def get_instance(cls) -> "TenantResourceGovernance":
        with cls._lock:
            if cls._instance is None:
                cls._instance = cls()
            return cls._instance

    @classmethod
    def reset(cls) -> None:
        with cls._lock:
            cls._instance = cls()

    def register_tenant_quota(
        self,
        tenant_id: str,
        requests_per_window: int = 60,
        window_seconds: float = 60.0,
        executions_per_window: int = 100,
        max_concurrent_executions: int = 10
    ) -> None:
        """Register custom quota constraints for a tenant."""
        if not tenant_id or not isinstance(tenant_id, str) or tenant_id.strip() in ("", "TNT-INVALID", "TNT-REJECTED"):
            raise ValueError(f"Invalid tenant_id '{tenant_id}' for quota registration.")

        tid = tenant_id.strip()
        with self._lock:
            self._configs[tid] = TenantQuotaConfig(
                requests_per_window=max(1, requests_per_window),
                window_seconds=max(0.01, float(window_seconds)),
                executions_per_window=max(1, executions_per_window),
                max_concurrent_executions=max(1, max_concurrent_executions)
            )

    def _get_config(self, tenant_id: str) -> TenantQuotaConfig:
        tid = tenant_id.strip() if tenant_id else "TNT-DEFAULT"
        return self._configs.get(tid, TenantQuotaConfig())

    def _get_state(self, tenant_id: str) -> TenantUsageState:
        tid = tenant_id.strip() if tenant_id else "TNT-DEFAULT"
        if tid not in self._states:
            self._states[tid] = TenantUsageState()
        return self._states[tid]

    def _purge_timestamps(self, timestamps: List[float], window_seconds: float, now: float) -> List[float]:
        cutoff = now - window_seconds
        return [t for t in timestamps if t > cutoff]

    def check_request_rate(self, tenant_id: str) -> Tuple[bool, str]:
        """Check if tenant request rate is within window limit."""
        with self._lock:
            now = time.time()
            cfg = self._get_config(tenant_id)
            state = self._get_state(tenant_id)
            state.request_timestamps = self._purge_timestamps(state.request_timestamps, cfg.window_seconds, now)

            if len(state.request_timestamps) >= cfg.requests_per_window:
                return False, "RATE_LIMITED"
            return True, "ALLOWED"

    def consume_request(self, tenant_id: str) -> Tuple[bool, str]:
        """Atomically check and record a request for rate limiting."""
        with self._lock:
            now = time.time()
            cfg = self._get_config(tenant_id)
            state = self._get_state(tenant_id)
            state.request_timestamps = self._purge_timestamps(state.request_timestamps, cfg.window_seconds, now)

            if len(state.request_timestamps) >= cfg.requests_per_window:
                return False, "RATE_LIMITED"

            state.request_timestamps.append(now)
            state.total_requests += 1
            return True, "ALLOWED"

    def check_execution_quota(self, tenant_id: str) -> Tuple[bool, str]:
        """Check if tenant execution quota and concurrency limits are within bounds."""
        with self._lock:
            now = time.time()
            cfg = self._get_config(tenant_id)
            state = self._get_state(tenant_id)
            state.execution_timestamps = self._purge_timestamps(state.execution_timestamps, cfg.window_seconds, now)

            if len(state.execution_timestamps) >= cfg.executions_per_window:
                return False, "QUOTA_EXCEEDED"

            if state.active_executions >= cfg.max_concurrent_executions:
                return False, "CONCURRENCY_LIMIT_REACHED"

            return True, "ALLOWED"

    def reserve_execution(self, tenant_id: str) -> Tuple[bool, str]:
        """Atomically reserve execution capacity for a tenant."""
        with self._lock:
            now = time.time()
            cfg = self._get_config(tenant_id)
            state = self._get_state(tenant_id)
            state.execution_timestamps = self._purge_timestamps(state.execution_timestamps, cfg.window_seconds, now)

            if len(state.execution_timestamps) >= cfg.executions_per_window:
                return False, "QUOTA_EXCEEDED"

            if state.active_executions >= cfg.max_concurrent_executions:
                return False, "CONCURRENCY_LIMIT_REACHED"

            state.execution_timestamps.append(now)
            state.active_executions += 1
            state.total_executions += 1
            return True, "ALLOWED"

    def release_execution(self, tenant_id: str) -> None:
        """Release an active execution concurrency reservation."""
        with self._lock:
            state = self._get_state(tenant_id)
            if state.active_executions > 0:
                state.active_executions -= 1

    def record_usage(
        self,
        tenant_id: str,
        provider_id: str,
        input_tokens: int = 0,
        output_tokens: int = 0,
        estimated_cost: float = 0.0
    ) -> None:
        """Record completed resource usage for a tenant."""
        with self._lock:
            state = self._get_state(tenant_id)
            state.input_tokens += max(0, input_tokens)
            state.output_tokens += max(0, output_tokens)
            state.estimated_cost_usd += max(0.0, estimated_cost)

    def get_tenant_status(self, tenant_id: str) -> Dict[str, Any]:
        """Get current usage status and remaining quota metrics for a tenant."""
        with self._lock:
            now = time.time()
            cfg = self._get_config(tenant_id)
            state = self._get_state(tenant_id)

            req_ts = self._purge_timestamps(state.request_timestamps, cfg.window_seconds, now)
            exec_ts = self._purge_timestamps(state.execution_timestamps, cfg.window_seconds, now)

            return {
                "tenant_id": tenant_id,
                "requests_in_window": len(req_ts),
                "requests_remaining": max(0, cfg.requests_per_window - len(req_ts)),
                "executions_in_window": len(exec_ts),
                "executions_remaining": max(0, cfg.executions_per_window - len(exec_ts)),
                "active_executions": state.active_executions,
                "max_concurrent_executions": cfg.max_concurrent_executions,
                "total_requests": state.total_requests,
                "total_executions": state.total_executions,
                "input_tokens": state.input_tokens,
                "output_tokens": state.output_tokens,
                "estimated_cost_usd": round(state.estimated_cost_usd, 6)
            }

    def clear(self) -> None:
        with self._lock:
            self._configs.clear()
            self._states.clear()
