# factory-corporation/corporate_economy/corporate_economy.py
"""Corporate Economy - Enterprise Accounting, Cash Flow & 3-to-24 Month Multi-Horizon Financial Forecasting."""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field


@dataclass
class MultiHorizonForecast:
    months_3_arr_usd: float
    months_6_arr_usd: float
    months_12_arr_usd: float
    months_24_arr_usd: float
    mrr_usd: float
    cash_flow_usd: float
    gross_margin_percent: float
    net_margin_percent: float
    monthly_burn_rate_usd: float
    total_developer_savings_usd: float

    def to_dict(self) -> Dict[str, Any]:
        return {
            "forecast_horizons": {
                "3_months_arr_usd": round(self.months_3_arr_usd, 2),
                "6_months_arr_usd": round(self.months_6_arr_usd, 2),
                "12_months_arr_usd": round(self.months_12_arr_usd, 2),
                "24_months_arr_usd": round(self.months_24_arr_usd, 2)
            },
            "mrr_usd": round(self.mrr_usd, 2),
            "cash_flow_usd": round(self.cash_flow_usd, 2),
            "gross_margin_percent": round(self.gross_margin_percent, 1),
            "net_margin_percent": round(self.net_margin_percent, 1),
            "monthly_burn_rate_usd": round(self.monthly_burn_rate_usd, 2),
            "total_developer_savings_usd": round(self.total_developer_savings_usd, 2)
        }


class CorporateEconomy:
    """Corporate Economy Engine managing enterprise multi-company cash flows and 24-month financial models."""

    def calculate_corporate_financials(
        self,
        active_companies_count: int = 1,
        monthly_ai_spend: float = 120.0
    ) -> MultiHorizonForecast:
        mrr_per_company = 2990.0  # $2990 MRR base SaaS tier per company
        current_mrr = mrr_per_company * active_companies_count

        m3_arr = current_mrr * 12.0
        m6_arr = m3_arr * 1.8
        m12_arr = m3_arr * 3.5
        m24_arr = m3_arr * 8.0

        cash_flow = current_mrr - monthly_ai_spend
        dev_savings = active_companies_count * 200.0 * 100.0  # 200 dev hrs @ $100/hr saved

        gross_margin = ((current_mrr - monthly_ai_spend) / max(1.0, current_mrr)) * 100.0
        net_margin = gross_margin - 5.0  # after general overhead

        return MultiHorizonForecast(
            months_3_arr_usd=m3_arr,
            months_6_arr_usd=m6_arr,
            months_12_arr_usd=m12_arr,
            months_24_arr_usd=m24_arr,
            mrr_usd=current_mrr,
            cash_flow_usd=cash_flow,
            gross_margin_percent=gross_margin,
            net_margin_percent=net_margin,
            monthly_burn_rate_usd=monthly_ai_spend,
            total_developer_savings_usd=dev_savings
        )
