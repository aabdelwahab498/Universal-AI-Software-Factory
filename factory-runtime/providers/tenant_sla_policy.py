# factory-runtime/providers/tenant_sla_policy.py
"""
Tenant SLA Tiers & Policy Enforcement Engine (v0.19.1 Step 4.5.2.6).
Defines canonical SLA tiers (FREE, STANDARD, PROFESSIONAL, ENTERPRISE),
manages deterministic tenant SLA policies, and configures TenantResourceGovernance
and ExecutionQueue scheduling priority per tenant.
"""

from __future__ import annotations
import enum
import threading
from typing import Dict, Any, List, Optional, Union
from dataclasses import dataclass, field

from .tenant_resource_governance import TenantResourceGovernance


class TenantSLATier(str, enum.Enum):
    FREE = "FREE"
    STANDARD = "STANDARD"
    PROFESSIONAL = "PROFESSIONAL"
    ENTERPRISE = "ENTERPRISE"


@dataclass
class TenantSLAPolicy:
    """Canonical SLA policy declaration for a tenant tier."""
    tier: TenantSLATier
    requests_per_window: int
    window_seconds: float
    executions_per_window: int
    max_concurrent_executions: int
    queue_priority_boost: int
    max_execution_timeout: float
    max_cost_per_window: float
    policy_version: str = "v1.0"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "tier": self.tier.value if isinstance(self.tier, enum.Enum) else str(self.tier),
            "requests_per_window": self.requests_per_window,
            "window_seconds": self.window_seconds,
            "executions_per_window": self.executions_per_window,
            "max_concurrent_executions": self.max_concurrent_executions,
            "queue_priority_boost": self.queue_priority_boost,
            "max_execution_timeout": self.max_execution_timeout,
            "max_cost_per_window": self.max_cost_per_window,
            "policy_version": self.policy_version
        }


DEFAULT_SLA_TIERS: Dict[TenantSLATier, TenantSLAPolicy] = {
    TenantSLATier.FREE: TenantSLAPolicy(
        tier=TenantSLATier.FREE,
        requests_per_window=10,
        window_seconds=60.0,
        executions_per_window=20,
        max_concurrent_executions=1,
        queue_priority_boost=0,
        max_execution_timeout=60.0,
        max_cost_per_window=1.0,
        policy_version="v1.0"
    ),
    TenantSLATier.STANDARD: TenantSLAPolicy(
        tier=TenantSLATier.STANDARD,
        requests_per_window=60,
        window_seconds=60.0,
        executions_per_window=100,
        max_concurrent_executions=3,
        queue_priority_boost=10,
        max_execution_timeout=180.0,
        max_cost_per_window=10.0,
        policy_version="v1.0"
    ),
    TenantSLATier.PROFESSIONAL: TenantSLAPolicy(
        tier=TenantSLATier.PROFESSIONAL,
        requests_per_window=300,
        window_seconds=60.0,
        executions_per_window=500,
        max_concurrent_executions=10,
        queue_priority_boost=30,
        max_execution_timeout=300.0,
        max_cost_per_window=50.0,
        policy_version="v1.0"
    ),
    TenantSLATier.ENTERPRISE: TenantSLAPolicy(
        tier=TenantSLATier.ENTERPRISE,
        requests_per_window=1200,
        window_seconds=60.0,
        executions_per_window=2000,
        max_concurrent_executions=50,
        queue_priority_boost=100,
        max_execution_timeout=600.0,
        max_cost_per_window=500.0,
        policy_version="v1.0"
    ),
}


class TenantSLARegistry:
    """
    Canonical SLA policy registry managing tenant SLA tier assignments
    and updating TenantResourceGovernance constraints.
    """

    _instance: Optional["TenantSLARegistry"] = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self._tenant_policies: Dict[str, TenantSLAPolicy] = {}

    @classmethod
    def get_instance(cls) -> "TenantSLARegistry":
        with cls._lock:
            if cls._instance is None:
                cls._instance = cls()
            return cls._instance

    @classmethod
    def reset(cls) -> None:
        with cls._lock:
            cls._instance = cls()

    def register_tenant_sla(
        self,
        tenant_id: str,
        tier: Union[TenantSLATier, str]
    ) -> TenantSLAPolicy:
        if not tenant_id or not isinstance(tenant_id, str) or tenant_id.strip() in ("", "TNT-INVALID", "TNT-UNKNOWN"):
            raise ValueError(f"Invalid tenant_id '{tenant_id}' for SLA registration.")

        tid = tenant_id.strip()
        tier_enum = self._parse_tier(tier)

        policy = DEFAULT_SLA_TIERS[tier_enum]

        with self._lock:
            self._tenant_policies[tid] = policy

        # Update TenantResourceGovernance canonical quota authority
        gov = TenantResourceGovernance.get_instance()
        gov.register_tenant_quota(
            tenant_id=tid,
            requests_per_window=policy.requests_per_window,
            window_seconds=policy.window_seconds,
            executions_per_window=policy.executions_per_window,
            max_concurrent_executions=policy.max_concurrent_executions
        )

        return policy

    def get_tenant_sla(self, tenant_id: str) -> TenantSLAPolicy:
        if not tenant_id or not isinstance(tenant_id, str) or tenant_id.strip() in ("TNT-UNKNOWN", "TNT-INVALID"):
            raise ValueError(f"Unknown or invalid tenant identity '{tenant_id}'.")

        tid = tenant_id.strip()
        with self._lock:
            if tid in self._tenant_policies:
                return self._tenant_policies[tid]
            
            # Default fallback policy for unregistered active tenants
            default_policy = DEFAULT_SLA_TIERS[TenantSLATier.STANDARD]
            self._tenant_policies[tid] = default_policy
            return default_policy

    def clear(self) -> None:
        with self._lock:
            self._tenant_policies.clear()

    def _parse_tier(self, tier: Union[TenantSLATier, str]) -> TenantSLATier:
        if isinstance(tier, TenantSLATier):
            return tier
        tier_str = str(tier).upper().strip()
        try:
            return TenantSLATier(tier_str)
        except ValueError:
            raise ValueError(f"Unsupported SLA tier '{tier}'. Must be one of {[t.value for t in TenantSLATier]}.")
