"""
Cost Analyzer (v0.17.0)
Cost breakdown, prediction modeling, and budget optimization recommendations.
"""

from typing import Dict, Any, List, Optional
try:
    from .usage_meter import UsageMeter
except ImportError:
    from usage_meter import UsageMeter


class CostAnalyzer:
    """
    Analyzes tenant resource consumption cost trends and optimization opportunities.
    """

    def __init__(self, usage_meter: Optional[UsageMeter] = None):
        self.usage_meter: UsageMeter = usage_meter or UsageMeter()

    def analyze_tenant_cost(self, tenant_id: str) -> Dict[str, Any]:
        """Calculates current monthly cost breakdown and forecasted month-end cost."""
        usage = self.usage_meter.get_tenant_usage(tenant_id)
        
        token_cost = (usage.get("ai_tokens", 0.0) / 1000.0) * 0.002
        execution_cost = (usage.get("execution_seconds", 0.0) / 3600.0) * 0.10
        storage_cost = (usage.get("storage_bytes", 0.0) / (1024.0 ** 3)) * 0.05

        current_total = token_cost + execution_cost + storage_cost
        forecast_total = current_total * 1.2

        return {
            "tenant_id": tenant_id,
            "current_cost_usd": round(current_total, 2),
            "forecasted_cost_usd": round(forecast_total, 2),
            "breakdown": {
                "ai_tokens_usd": round(token_cost, 2),
                "execution_seconds_usd": round(execution_cost, 2),
                "storage_usd": round(storage_cost, 2)
            },
            "optimization_recommendations": [
                "Enable caching to reduce redundant LLM token usage",
                "Use lower-tier model for basic linting checks"
            ]
        }
