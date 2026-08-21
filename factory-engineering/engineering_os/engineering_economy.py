# factory-engineering/engineering_os/engineering_economy.py
"""Engineering Economy - AI Economics, cost breakdown, human savings calculation, and budget tracking."""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field


@dataclass
class CostReport:
    token_cost: float = 0.0
    model_cost: float = 0.0
    infra_cost: float = 0.0
    storage_cost: float = 0.0
    execution_cost: float = 0.0
    total_ai_cost: float = 0.0
    estimated_human_hours: float = 0.0
    estimated_human_cost: float = 0.0
    estimated_savings: float = 0.0
    roi_percent: float = 0.0
    monthly_burn_rate: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "token_cost": round(self.token_cost, 4),
            "model_cost": round(self.model_cost, 4),
            "infra_cost": round(self.infra_cost, 4),
            "storage_cost": round(self.storage_cost, 4),
            "execution_cost": round(self.execution_cost, 4),
            "total_ai_cost": round(self.total_ai_cost, 4),
            "estimated_human_hours": round(self.estimated_human_hours, 2),
            "estimated_human_cost": round(self.estimated_human_cost, 2),
            "estimated_savings": round(self.estimated_savings, 2),
            "roi_percent": round(self.roi_percent, 2),
            "monthly_burn_rate": round(self.monthly_burn_rate, 2),
        }


class EngineeringEconomy:
    """Calculates AI vs Human software engineering economics and manages budgets."""

    DEFAULT_HUMAN_HOURLY_RATE = 100.0  # $100/hr average senior engineer rate

    def __init__(self, human_hourly_rate: float = DEFAULT_HUMAN_HOURLY_RATE) -> None:
        self.human_hourly_rate = human_hourly_rate
        self._department_budgets: Dict[str, float] = {}
        self._department_spending: Dict[str, float] = {}
        self._project_budgets: Dict[str, float] = {}
        self._project_spending: Dict[str, float] = {}

    def set_department_budget(self, department: str, budget: float) -> None:
        self._department_budgets[department.lower()] = budget

    def set_project_budget(self, project_id: str, budget: float) -> None:
        self._project_budgets[project_id] = budget

    def record_expense(self, department: str, project_id: str, cost: float) -> None:
        dept_key = department.lower()
        self._department_spending[dept_key] = self._department_spending.get(dept_key, 0.0) + cost
        self._project_spending[project_id] = self._project_spending.get(project_id, 0.0) + cost

    def calculate_cost_report(
        self,
        tokens_used: int,
        execution_seconds: float,
        storage_gb: float = 1.0,
        estimated_human_hours: float = 40.0
    ) -> CostReport:
        token_cost = (tokens_used / 1_000_000) * 2.0  # Avg $2 per 1M tokens
        model_cost = token_cost * 1.2
        infra_cost = (execution_seconds / 3600.0) * 0.50  # $0.50 per compute hour
        storage_cost = storage_gb * 0.02  # $0.02 per GB
        execution_cost = infra_cost + storage_cost

        total_ai_cost = token_cost + model_cost + execution_cost
        estimated_human_cost = estimated_human_hours * self.human_hourly_rate
        estimated_savings = max(0.0, estimated_human_cost - total_ai_cost)

        roi = ((estimated_savings) / max(total_ai_cost, 0.01)) * 100.0
        monthly_burn = total_ai_cost * 30  # estimated projection

        return CostReport(
            token_cost=token_cost,
            model_cost=model_cost,
            infra_cost=infra_cost,
            storage_cost=storage_cost,
            execution_cost=execution_cost,
            total_ai_cost=total_ai_cost,
            estimated_human_hours=estimated_human_hours,
            estimated_human_cost=estimated_human_cost,
            estimated_savings=estimated_savings,
            roi_percent=roi,
            monthly_burn_rate=monthly_burn
        )

    def get_budget_summary(self) -> Dict[str, Any]:
        return {
            "department_budgets": self._department_budgets,
            "department_spending": self._department_spending,
            "project_budgets": self._project_budgets,
            "project_spending": self._project_spending,
            "total_spending_usd": round(sum(self._project_spending.values()), 4)
        }
