"""
SLA Manager (v0.16.0)
SLA, SLO, and SLI metrics calculation engine tracking 99.99% uptime goals and error budgets.
"""

from typing import Dict, Any, List, Optional


class SLAManager:
    """
    Manages SLA availability targets, SLO thresholds, and error budget consumption.
    """

    def __init__(self, target_availability_pct: float = 99.99):
        self.target_availability_pct: float = target_availability_pct
        self.total_uptime_minutes: float = 43195.0
        self.total_downtime_minutes: float = 5.0

    def calculate_availability(self) -> float:
        """Calculates current availability percentage."""
        total = self.total_uptime_minutes + self.total_downtime_minutes
        if total == 0:
            return 100.0
        return (self.total_uptime_minutes / total) * 100.0

    def get_error_budget(self) -> Dict[str, Any]:
        """Calculates remaining error budget minutes and percentage."""
        allowed_downtime = (100.0 - self.target_availability_pct) * 43200.0 / 100.0  # Monthly budget
        remaining = max(0.0, allowed_downtime - self.total_downtime_minutes)
        return {
            "target_sla_pct": self.target_availability_pct,
            "current_availability_pct": self.calculate_availability(),
            "allowed_downtime_minutes": allowed_downtime,
            "used_downtime_minutes": self.total_downtime_minutes,
            "remaining_error_budget_minutes": remaining,
            "error_budget_remaining_pct": (remaining / allowed_downtime * 100.0) if allowed_downtime > 0 else 0.0
        }
