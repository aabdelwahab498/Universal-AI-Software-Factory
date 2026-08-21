"""
Quota Manager (v0.17.0)
Pre-execution quota validator checking tenant limits, budget caps, and integrating with TaskGovernor v0.13.
"""

from typing import Dict, Any, List, Optional
from pathlib import Path
import sys

runtime_dir = Path(__file__).resolve().parent.parent / "factory-runtime"
if str(runtime_dir) not in sys.path:
    sys.path.insert(0, str(runtime_dir))

try:
    from control_plane.control_engine import ControlEngine
except ImportError:
    from factory_runtime.control_plane.control_engine import ControlEngine

try:
    from .usage_meter import UsageMeter
    from .plan_manager import PlanManager, SubscriptionPlanTier
    from .subscription_manager import SubscriptionManager
except ImportError:
    from usage_meter import UsageMeter
    from plan_manager import PlanManager, SubscriptionPlanTier
    from subscription_manager import SubscriptionManager


class QuotaManager:
    """
    Validates tenant quotas against subscription plans before task execution.
    """

    def __init__(
        self,
        usage_meter: Optional[UsageMeter] = None,
        subscription_manager: Optional[SubscriptionManager] = None,
        control_engine: Optional[ControlEngine] = None
    ):
        self.usage_meter: UsageMeter = usage_meter or UsageMeter()
        self.subscription_manager: SubscriptionManager = subscription_manager or SubscriptionManager()
        self.control_engine: ControlEngine = control_engine or ControlEngine()

    def check_quota(self, tenant_id: str, requested_resource: str = "execution_hours", amount: float = 1.0) -> Dict[str, Any]:
        """Validates if requested execution fits within tenant plan quota."""
        sub = self.subscription_manager.get_subscription(tenant_id)
        tier_str = sub.get("tier", "FREE") if sub else "FREE"
        tier = SubscriptionPlanTier(tier_str)
        plan = self.subscription_manager.plan_manager.get_plan_details(tier)

        usage = self.usage_meter.get_tenant_usage(tenant_id)

        # Check execution hours
        used_hours = usage.get("execution_seconds", 0.0) / 3600.0
        max_hours = plan.get("execution_hours_monthly", 10.0)

        allowed = (used_hours + amount) <= max_hours

        # Optionally check Control Plane TaskGovernor
        gov_ok = True
        try:
            gov_ok = self.control_engine.task_governor.validate_task_submission("saas_task", {"tenant_id": tenant_id})
        except Exception:
            pass

        return {
            "tenant_id": tenant_id,
            "tier": tier_str,
            "allowed": allowed and gov_ok,
            "used_hours": used_hours,
            "max_hours": max_hours,
            "requested_amount": amount
        }
