# factory-company/company_economy/company_economy.py
"""Company Economy - Financial accounting, revenue, profit, burn rate, and annual forecasts."""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field


@dataclass
class FinancialForecastReport:
    total_ai_cost_usd: float
    cloud_infra_cost_usd: float
    storage_bandwidth_cost_usd: float
    developer_hours_saved: float
    developer_cost_saved_usd: float
    net_founder_profit_usd: float
    projected_monthly_mrr_usd: float
    projected_annual_arr_usd: float
    gross_margin_percent: float
    roi_percent: float
    monthly_burn_rate_usd: float

    def to_dict(self) -> Dict[str, Any]:
        return {
            "total_ai_cost_usd": round(self.total_ai_cost_usd, 2),
            "cloud_infra_cost_usd": round(self.cloud_infra_cost_usd, 2),
            "storage_bandwidth_cost_usd": round(self.storage_bandwidth_cost_usd, 2),
            "developer_hours_saved": round(self.developer_hours_saved, 1),
            "developer_cost_saved_usd": round(self.developer_cost_saved_usd, 2),
            "net_founder_profit_usd": round(self.net_founder_profit_usd, 2),
            "projected_monthly_mrr_usd": round(self.projected_monthly_mrr_usd, 2),
            "projected_annual_arr_usd": round(self.projected_annual_arr_usd, 2),
            "gross_margin_percent": round(self.gross_margin_percent, 1),
            "roi_percent": round(self.roi_percent, 1),
            "monthly_burn_rate_usd": round(self.monthly_burn_rate_usd, 2)
        }


class CompanyEconomy:
    """Enterprise financial accounting and business economy forecasting for solo founders."""

    DEFAULT_DEV_HOURLY_RATE = 100.0

    def generate_financial_forecast(
        self,
        estimated_ai_cost: float = 25.0,
        estimated_dev_hours: float = 160.0
    ) -> FinancialForecastReport:
        cloud_infra = 5.0
        storage_bw = 2.0
        total_ai = estimated_ai_cost + cloud_infra + storage_bw

        dev_saved_cost = estimated_dev_hours * self.DEFAULT_DEV_HOURLY_RATE
        net_profit = dev_saved_cost - total_ai

        projected_mrr = 2490.0  # Estimated 10 SaaS customers @ $249/mo
        projected_arr = projected_mrr * 12.0

        gross_margin = ((dev_saved_cost - total_ai) / max(1.0, dev_saved_cost)) * 100.0
        roi = (net_profit / max(0.01, total_ai)) * 100.0
        monthly_burn = total_ai * 4.0

        return FinancialForecastReport(
            total_ai_cost_usd=total_ai,
            cloud_infra_cost_usd=cloud_infra,
            storage_bandwidth_cost_usd=storage_bw,
            developer_hours_saved=estimated_dev_hours,
            developer_cost_saved_usd=dev_saved_cost,
            net_founder_profit_usd=net_profit,
            projected_monthly_mrr_usd=projected_mrr,
            projected_annual_arr_usd=projected_arr,
            gross_margin_percent=gross_margin,
            roi_percent=roi,
            monthly_burn_rate_usd=monthly_burn
        )
