# factory-runtime/providers/tenant_finops.py
"""
Tenant FinOps, Usage Attribution & Cost Governance Engine (v0.19.1 Step 4.5.3).
Provides deterministic versioned model pricing, usage attribution, budget policy enforcement
(ALLOWED, WARNING, COST_LIMIT_REACHED, COST_UNKNOWN, POLICY_BLOCKED), and post-execution cost reconciliation.
Enforces strict domain boundary: ProviderRouter is NEVER called when pre-execution cost policy blocks a request.
"""

from __future__ import annotations
import time
import enum
import uuid
import threading
from typing import Dict, Any, List, Optional, Tuple, Union
from dataclasses import dataclass, field


class TenantFinOpsDecision(str, enum.Enum):
    ALLOWED = "ALLOWED"
    WARNING = "WARNING"
    COST_LIMIT_REACHED = "COST_LIMIT_REACHED"
    COST_UNKNOWN = "COST_UNKNOWN"
    POLICY_BLOCKED = "POLICY_BLOCKED"


@dataclass
class ModelPricingConfig:
    """Versioned pricing configuration for a specific provider and model."""
    provider_id: str
    model_id: str
    input_cost_per_1k_tokens: float
    output_cost_per_1k_tokens: float
    pricing_version: str = "2026-08-v1"
    currency: str = "USD"


@dataclass
class TenantCostRecord:
    """Immutable post-execution cost attribution record."""
    record_id: str
    tenant_id: str
    execution_id: str
    provider_id: str
    model_id: str
    input_tokens: int
    output_tokens: int
    total_tokens: int
    usage_available: bool
    pricing_version: str
    calculated_cost: float
    currency: str = "USD"
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "record_id": self.record_id,
            "tenant_id": self.tenant_id,
            "execution_id": self.execution_id,
            "provider_id": self.provider_id,
            "model_id": self.model_id,
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "total_tokens": self.total_tokens,
            "usage_available": self.usage_available,
            "pricing_version": self.pricing_version,
            "calculated_cost": round(self.calculated_cost, 6),
            "currency": self.currency,
            "timestamp": self.timestamp
        }


class ModelPricingRegistry:
    """
    Canonical versioned model pricing registry.
    Calculates deterministic costs based on configuration-driven pricing data.
    """

    _instance: Optional["ModelPricingRegistry"] = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self._pricing: Dict[Tuple[str, str], ModelPricingConfig] = {}
        self._seed_default_pricing()

    @classmethod
    def get_instance(cls) -> "ModelPricingRegistry":
        with cls._lock:
            if cls._instance is None:
                cls._instance = cls()
            return cls._instance

    @classmethod
    def reset(cls) -> None:
        with cls._lock:
            cls._instance = cls()

    def _seed_default_pricing(self) -> None:
        defaults = [
            ModelPricingConfig("openai", "gpt-4", 0.03, 0.06, "2026-08-v1"),
            ModelPricingConfig("openai", "gpt-3.5-turbo", 0.0015, 0.002, "2026-08-v1"),
            ModelPricingConfig("openai", "mock-openai", 0.001, 0.001, "2026-08-v1"),
            ModelPricingConfig("gemini", "gemini-1.5-pro", 0.00125, 0.005, "2026-08-v1"),
            ModelPricingConfig("gemini", "gemini-1.5-flash", 0.000075, 0.0003, "2026-08-v1"),
            ModelPricingConfig("gemini", "mock-gemini", 0.0001, 0.0001, "2026-08-v1"),
            ModelPricingConfig("factory-internal", "default-model", 0.001, 0.001, "2026-08-v1"),
        ]
        for cfg in defaults:
            key = (cfg.provider_id.lower().strip(), cfg.model_id.lower().strip())
            self._pricing[key] = cfg

    def register_pricing(self, config: ModelPricingConfig) -> None:
        key = (config.provider_id.lower().strip(), config.model_id.lower().strip())
        with self._lock:
            self._pricing[key] = config

    def calculate_cost(
        self,
        provider_id: str,
        model_id: str,
        input_tokens: int,
        output_tokens: int
    ) -> Tuple[float, str, bool]:
        """
        Calculates cost from registered model pricing configuration.
        Returns (calculated_cost, pricing_version, cost_known_boolean).
        Unknown provider/model pricing MUST return cost_known=False and version="COST_UNKNOWN".
        """
        pid = provider_id.lower().strip() if provider_id else "unknown"
        mid = model_id.lower().strip() if model_id else "default-model"
        key = (pid, mid)

        with self._lock:
            cfg = self._pricing.get(key)
            if not cfg:
                # Try fallback matching by provider alone or default model
                fallback_key = (pid, "default-model")
                cfg = self._pricing.get(fallback_key)

        if not cfg:
            return 0.0, "COST_UNKNOWN", False

        in_cost = (input_tokens / 1000.0) * cfg.input_cost_per_1k_tokens
        out_cost = (output_tokens / 1000.0) * cfg.output_cost_per_1k_tokens
        total_cost = in_cost + out_cost
        return total_cost, cfg.pricing_version, True


@dataclass
class TenantFinOpsPolicy:
    """Financial budget constraints and model permissions for a tenant."""
    monthly_budget_usd: float = 100.0
    warning_threshold_pct: float = 80.0
    hard_ceiling_usd: float = 100.0
    allowed_models: List[str] = field(default_factory=list)  # Empty list = all models allowed


class TenantFinOpsEngine:
    """
    Canonical tenant-scoped FinOps & cost governance engine.
    Atomically tracks usage, calculates versioned costs, manages budget policy decisions,
    and performs post-execution reconciliation per tenant.
    """

    _instance: Optional["TenantFinOpsEngine"] = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.pricing_registry = ModelPricingRegistry.get_instance()
        self._policies: Dict[str, TenantFinOpsPolicy] = {}
        self._tenant_spend: Dict[str, float] = {}
        self._tenant_records: Dict[str, List[TenantCostRecord]] = {}

    @classmethod
    def get_instance(cls) -> "TenantFinOpsEngine":
        with cls._lock:
            if cls._instance is None:
                cls._instance = cls()
            return cls._instance

    @classmethod
    def reset(cls) -> None:
        with cls._lock:
            cls._instance = cls()

    def set_tenant_policy(
        self,
        tenant_id: str,
        monthly_budget_usd: float = 100.0,
        warning_threshold_pct: float = 80.0,
        hard_ceiling_usd: float = 100.0,
        allowed_models: Optional[List[str]] = None
    ) -> None:
        if not tenant_id or not isinstance(tenant_id, str) or tenant_id.strip() in ("", "TNT-INVALID", "TNT-UNKNOWN"):
            raise ValueError(f"Invalid tenant_id '{tenant_id}' for FinOps policy registration.")

        tid = tenant_id.strip()
        models = [m.lower().strip() for m in (allowed_models or [])]
        with self._lock:
            self._policies[tid] = TenantFinOpsPolicy(
                monthly_budget_usd=max(0.0, monthly_budget_usd),
                warning_threshold_pct=max(0.0, min(100.0, warning_threshold_pct)),
                hard_ceiling_usd=max(0.0, hard_ceiling_usd),
                allowed_models=models
            )

    def get_tenant_policy(self, tenant_id: str) -> TenantFinOpsPolicy:
        tid = tenant_id.strip() if tenant_id else "TNT-DEFAULT"
        with self._lock:
            return self._policies.get(tid, TenantFinOpsPolicy())

    def check_pre_execution_budget(
        self,
        tenant_id: str,
        provider_id: str,
        model_id: Optional[str] = None
    ) -> Tuple[bool, TenantFinOpsDecision]:
        """
        Evaluates financial policy prior to execution.
        Returns (allowed_boolean, TenantFinOpsDecision).
        """
        if not tenant_id or tenant_id.strip() in ("TNT-UNKNOWN", "TNT-INVALID"):
            raise ValueError(f"Unknown or invalid tenant identity '{tenant_id}' for budget check.")

        tid = tenant_id.strip()
        pol = self.get_tenant_policy(tid)
        mid = (model_id or "default-model").lower().strip()

        # Check allowed models constraint
        if pol.allowed_models and mid not in pol.allowed_models and f"{provider_id}:{mid}" not in pol.allowed_models:
            return False, TenantFinOpsDecision.POLICY_BLOCKED

        with self._lock:
            current_spend = self._tenant_spend.get(tid, 0.0)

        # Check hard budget ceiling
        if current_spend >= pol.hard_ceiling_usd:
            return False, TenantFinOpsDecision.COST_LIMIT_REACHED

        # Check warning threshold
        warning_level = (pol.warning_threshold_pct / 100.0) * pol.hard_ceiling_usd
        if current_spend >= warning_level:
            return True, TenantFinOpsDecision.WARNING

        return True, TenantFinOpsDecision.ALLOWED

    def reconcile_post_execution_cost(
        self,
        tenant_id: str,
        execution_id: str,
        provider_id: str,
        model_id: str,
        input_tokens: int,
        output_tokens: int,
        usage_available: bool = True
    ) -> TenantCostRecord:
        """
        Calculates and attributes cost post-execution, updates spend, and records history.
        """
        tid = tenant_id.strip() if tenant_id else "TNT-DEFAULT"
        eid = execution_id.strip() if execution_id else f"exec-{uuid.uuid4().hex[:8]}"
        pid = provider_id.strip() if provider_id else "unknown"
        mid = model_id.strip() if model_id else "default-model"

        if not usage_available:
            cost = 0.0
            version = "USAGE_UNAVAILABLE"
        else:
            cost, version, known = self.pricing_registry.calculate_cost(pid, mid, input_tokens, output_tokens)

        rec_id = f"cost-{uuid.uuid4().hex[:10]}"
        rec = TenantCostRecord(
            record_id=rec_id,
            tenant_id=tid,
            execution_id=eid,
            provider_id=pid,
            model_id=mid,
            input_tokens=input_tokens if usage_available else 0,
            output_tokens=output_tokens if usage_available else 0,
            total_tokens=(input_tokens + output_tokens) if usage_available else 0,
            usage_available=usage_available,
            pricing_version=version,
            calculated_cost=cost,
            currency="USD",
            timestamp=time.time()
        )

        with self._lock:
            self._tenant_spend[tid] = self._tenant_spend.get(tid, 0.0) + cost
            if tid not in self._tenant_records:
                self._tenant_records[tid] = []
            self._tenant_records[tid].append(rec)

        return rec

    def get_tenant_usage_summary(self, tenant_id: str) -> Dict[str, Any]:
        """
        Returns tenant-scoped usage summary and budget status.
        Cross-tenant access is strictly isolated.
        """
        if not tenant_id or tenant_id.strip() in ("TNT-UNKNOWN", "TNT-INVALID"):
            raise ValueError(f"Unknown or invalid tenant identity '{tenant_id}'.")

        tid = tenant_id.strip()
        pol = self.get_tenant_policy(tid)

        with self._lock:
            current_spend = self._tenant_spend.get(tid, 0.0)
            records = list(self._tenant_records.get(tid, []))

        total_in = sum(r.input_tokens for r in records)
        total_out = sum(r.output_tokens for r in records)
        total_reqs = len(records)

        allowed, decision = self.check_pre_execution_budget(tid, "openai")

        return {
            "tenant_id": tid,
            "total_requests": total_reqs,
            "total_input_tokens": total_in,
            "total_output_tokens": total_out,
            "total_tokens": total_in + total_out,
            "accumulated_cost_usd": round(current_spend, 6),
            "monthly_budget_usd": pol.monthly_budget_usd,
            "hard_ceiling_usd": pol.hard_ceiling_usd,
            "budget_remaining_usd": round(max(0.0, pol.hard_ceiling_usd - current_spend), 6),
            "budget_decision": decision.value,
            "currency": "USD"
        }

    def get_tenant_records(self, tenant_id: str) -> List[Dict[str, Any]]:
        tid = tenant_id.strip() if tenant_id else "TNT-DEFAULT"
        with self._lock:
            recs = list(self._tenant_records.get(tid, []))
        return [r.to_dict() for r in recs]

    def clear(self) -> None:
        with self._lock:
            self._policies.clear()
            self._tenant_spend.clear()
            self._tenant_records.clear()
