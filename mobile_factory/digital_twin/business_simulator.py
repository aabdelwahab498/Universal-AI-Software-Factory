"""
Business Simulator (v1.0.0)
Predicts economic outcomes for a DigitalTwin project including:
Revenue, ROI, MRR, ARR, Cash Flow, Burn Rate, Break-even month, Profit Margin,
Market Adoption rate, and Growth trajectory.
"""

from __future__ import annotations
from typing import Dict, Any
from mobile_factory.digital_twin.models import DigitalTwin, SimulationScenario, EconomicSimulation


class BusinessSimulator:
    """
    Simulates business economics, monetization performance, and growth metrics.
    """

    def simulate_business(
        self,
        twin: DigitalTwin,
        scenario: SimulationScenario
    ) -> EconomicSimulation:
        """
        Runs economic simulation for the DigitalTwin under given scenario conditions.
        """
        biz_spec = twin.business_spec
        base_mrr = biz_spec.get("estimated_mrr", 50000.0)
        unprofitable = scenario.unprofitable_test or biz_spec.get("unprofitable", False)
        
        if unprofitable:
            # Force unprofitable parameters
            monthly_rev = 2000.0
            mrr = 2000.0
            arr = 24000.0
            burn_rate = 25000.0
            cash_flow = -23000.0
            roi = -75.0
            break_even = 48  # 4 years
            profit_margin = -1150.0
            growth = 2.0
            adoption = 1.5
        else:
            scale_multiplier = min(5.0, max(0.5, scenario.target_concurrent_users / 10000.0))
            mrr = round(base_mrr * scale_multiplier, 2)
            monthly_rev = mrr
            arr = round(mrr * 12.0, 2)
            burn_rate = round(max(5000.0, mrr * 0.35), 2)
            cash_flow = round(monthly_rev - burn_rate, 2)
            profit_margin = round(((monthly_rev - burn_rate) / monthly_rev) * 100.0, 2)
            break_even = 6 if profit_margin > 0 else 24
            roi = round(profit_margin * 3.5, 2)
            growth = 25.0
            adoption = 15.0

        return EconomicSimulation(
            monthly_revenue=monthly_rev,
            roi_percentage=roi,
            mrr=mrr,
            arr=arr,
            cash_flow=cash_flow,
            burn_rate=burn_rate,
            break_even_months=break_even,
            profit_margin_pct=profit_margin,
            market_adoption_rate_pct=adoption,
            growth_rate_pct=growth
        )
