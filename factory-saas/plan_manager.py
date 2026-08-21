"""
Plan Manager (v0.17.0)
Tiered subscription plans (Free, Developer, Professional, Team, Enterprise) and quota definitions.
"""

from enum import Enum
from typing import Dict, Any, List, Optional


class SubscriptionPlanTier(str, Enum):
    FREE = "FREE"
    DEVELOPER = "DEVELOPER"
    PROFESSIONAL = "PROFESSIONAL"
    TEAM = "TEAM"
    ENTERPRISE = "ENTERPRISE"


class PlanManager:
    """
    Manages plan definitions and feature/quota boundaries per tier.
    """

    def __init__(self):
        self.plans: Dict[str, Dict[str, Any]] = {
            SubscriptionPlanTier.FREE.value: {
                "name": "Free Tier",
                "monthly_price_usd": 0.0,
                "max_projects": 3,
                "max_agents": 2,
                "execution_hours_monthly": 10.0,
                "storage_gb": 5.0,
                "api_rate_limit_rpm": 60
            },
            SubscriptionPlanTier.DEVELOPER.value: {
                "name": "Developer Tier",
                "monthly_price_usd": 29.0,
                "max_projects": 10,
                "max_agents": 5,
                "execution_hours_monthly": 50.0,
                "storage_gb": 20.0,
                "api_rate_limit_rpm": 300
            },
            SubscriptionPlanTier.PROFESSIONAL.value: {
                "name": "Professional Tier",
                "monthly_price_usd": 99.0,
                "max_projects": 50,
                "max_agents": 15,
                "execution_hours_monthly": 250.0,
                "storage_gb": 100.0,
                "api_rate_limit_rpm": 1200
            },
            SubscriptionPlanTier.TEAM.value: {
                "name": "Team Tier",
                "monthly_price_usd": 299.0,
                "max_projects": 200,
                "max_agents": 50,
                "execution_hours_monthly": 1000.0,
                "storage_gb": 500.0,
                "api_rate_limit_rpm": 3000
            },
            SubscriptionPlanTier.ENTERPRISE.value: {
                "name": "Enterprise Tier",
                "monthly_price_usd": 999.0,
                "max_projects": 10000,
                "max_agents": 1000,
                "execution_hours_monthly": 10000.0,
                "storage_gb": 5000.0,
                "api_rate_limit_rpm": 10000
            }
        }

    def get_plan_details(self, tier: SubscriptionPlanTier) -> Dict[str, Any]:
        """Retrieves plan limit specifications."""
        return self.plans.get(tier.value, self.plans[SubscriptionPlanTier.FREE.value])
