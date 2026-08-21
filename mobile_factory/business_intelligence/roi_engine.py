"""
ROI Analysis Engine (v1.0.0)
Calculates total investment required, projected revenues, payback period, profit margins, and ROI score.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.business_intelligence.models import (
    ROIAnalysis, CostEstimate, PricingStrategy
)


class ROIAnalysisEngine:
    """
    Autonomous Return on Investment (ROI) and financial profitability analyzer.
    """

    def calculate_roi(
        self,
        cost_estimate: CostEstimate,
        pricing: PricingStrategy,
        unprofitable: bool = False
    ) -> ROIAnalysis:
        """
        Calculates total investment required, Year 1 projected revenue, payback period, and profit margins.

        Returns:
            ROIAnalysis object.
        """
        if unprofitable or pricing.break_even_months >= 100:
            return ROIAnalysis(
                investment_required_usd=cost_estimate.total_upfront_cost_usd,
                year_1_revenue_usd=pricing.arr_usd,
                payback_period_months=999,
                profit_margin_percentage=-85.0,
                roi_score=5.0  # Deficit
            )

        investment = cost_estimate.total_upfront_cost_usd
        year_1_rev = pricing.arr_usd
        monthly_op = cost_estimate.total_monthly_operational_usd
        year_1_op = monthly_op * 12.0
        year_1_profit = year_1_rev - year_1_op

        margin = (year_1_profit / year_1_rev * 100.0) if year_1_rev > 0 else 0.0
        roi_score = min(100.0, max(0.0, (year_1_profit / investment * 100.0)))

        return ROIAnalysis(
            investment_required_usd=investment,
            year_1_revenue_usd=year_1_rev,
            payback_period_months=pricing.break_even_months,
            profit_margin_percentage=margin,
            roi_score=roi_score
        )
