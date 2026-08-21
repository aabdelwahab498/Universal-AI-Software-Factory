"""
Subscription Manager (v0.17.0)
Subscription lifecycle management (create, upgrade, downgrade, cancel).
"""

import time
import uuid
from typing import Dict, Any, List, Optional
try:
    from .plan_manager import SubscriptionPlanTier, PlanManager
except ImportError:
    from plan_manager import SubscriptionPlanTier, PlanManager


class SubscriptionManager:
    """
    Manages active tenant subscriptions and tier transitions.
    """

    def __init__(self, plan_manager: Optional[PlanManager] = None):
        self.plan_manager: PlanManager = plan_manager or PlanManager()
        self.subscriptions: Dict[str, Dict[str, Any]] = {}

    def subscribe(self, tenant_id: str, tier: SubscriptionPlanTier = SubscriptionPlanTier.DEVELOPER) -> Dict[str, Any]:
        """Subscribes a tenant to a subscription plan tier."""
        sub_id = f"SUB-{uuid.uuid4().hex[:6].upper()}"
        plan = self.plan_manager.get_plan_details(tier)
        record = {
            "subscription_id": sub_id,
            "tenant_id": tenant_id,
            "tier": tier.value,
            "plan_name": plan["name"],
            "status": "ACTIVE",
            "start_time": time.time(),
            "renews_at": time.time() + 2592000.0  # 30 days
        }
        self.subscriptions[tenant_id] = record
        return record

    def change_subscription(self, tenant_id: str, new_tier: SubscriptionPlanTier) -> Dict[str, Any]:
        """Upgrades or downgrades a tenant subscription tier."""
        if tenant_id in self.subscriptions:
            sub = self.subscriptions[tenant_id]
            plan = self.plan_manager.get_plan_details(new_tier)
            sub["tier"] = new_tier.value
            sub["plan_name"] = plan["name"]
            return sub
        return self.subscribe(tenant_id, new_tier)

    def get_subscription(self, tenant_id: str) -> Optional[Dict[str, Any]]:
        """Retrieves tenant subscription record."""
        return self.subscriptions.get(tenant_id)
