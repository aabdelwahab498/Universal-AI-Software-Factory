"""
Economic Report Builder (v1.0.0)
Generates BUSINESS_INTELLIGENCE_REPORT.md containing Market Score, Cost Breakdown,
Revenue Forecast, ROI Analysis, Pricing Recommendation, Economic Risks, and Final Investment Decision.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.business_intelligence.models import EconomicReport


class EconomicReportBuilder:
    """
    Markdown report builder for Business Intelligence & Economic Optimization Engine.
    """

    def build_markdown_report(
        self,
        report: EconomicReport,
        optimization: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Generates BUSINESS_INTELLIGENCE_REPORT.md content.

        Returns:
            Formatted Markdown string.
        """
        market = report.market_analysis
        rev = report.revenue_model
        pricing = report.pricing_strategy
        cost = report.cost_estimate
        roi = report.roi_analysis
        decision = report.investment_decision

        md = []
        md.append(f"# BUSINESS_INTELLIGENCE_REPORT — Business & Economic Report — {report.product_name}")
        md.append("")
        md.append(f"**Generated At**: `{report.generated_at}`")
        md.append(f"**Investment Decision**: `{'APPROVED' if decision.approved else 'REJECTED'}`")
        md.append(f"**Strategic Recommendation**: `{decision.recommendation}`")
        md.append(f"**Market Opportunity Score**: `{market.market_opportunity_score}/100.0`")
        md.append(f"**ROI Score**: `{roi.roi_score:.1f}%`")
        md.append("")

        md.append("## 1. Market Feasibility & TAM/SAM/SOM Analysis")
        md.append(f"- **Total Addressable Market (TAM)**: `${market.tam_usd:,.2f}`")
        md.append(f"- **Serviceable Addressable Market (SAM)**: `${market.sam_usd:,.2f}`")
        md.append(f"- **Serviceable Obtainable Market (SOM)**: `${market.som_usd:,.2f}`")
        md.append("- **Competitors**: " + ", ".join(market.competitors))
        md.append(f"- **Market CAGR Growth**: `{market.growth_cagr_percentage}%`")
        md.append("")

        md.append("## 2. Business & Monetization Model")
        md.append(f"- **Model Type**: `{rev.model_type}`")
        md.append(f"- **Revenue Stream**: {rev.primary_revenue_stream}")
        md.append(f"- **CAC**: `${rev.cac_usd:.2f}` | **LTV**: `${rev.ltv_usd:.2f}` | **LTV/CAC Ratio**: `{rev.ltv_cac_ratio:.1f}x`")
        md.append("")

        md.append("## 3. Comprehensive Cost Estimation Model")
        md.append(f"- **Upfront Development Effort**: `${cost.total_upfront_cost_usd:,.2f}`")
        md.append(f"  - Frontend: `${cost.development_cost.frontend_effort_usd:,.2f}` | Backend: `${cost.development_cost.backend_effort_usd:,.2f}` | Mobile: `${cost.development_cost.mobile_effort_usd:,.2f}` | AI: `${cost.development_cost.ai_effort_usd:,.2f}`")
        md.append(f"- **Monthly Cloud Infrastructure**: `${cost.infrastructure_cost.total_monthly_infrastructure_usd:,.2f}/mo`")
        md.append(f"- **Monthly AI Inference & Storage**: `${cost.ai_cost.total_monthly_ai_cost_usd:,.2f}/mo` (Prompt Caching Savings: `${cost.ai_cost.prompt_caching_savings_usd:,.2f}`)")
        md.append(f"- **Total Monthly Operational Overhead**: `${cost.total_monthly_operational_usd:,.2f}/mo`")
        md.append("")

        md.append("## 4. Pricing Tiers & Financial Projections")
        md.append(f"- **Basic Tier**: `${pricing.basic_monthly_usd:.2f}/mo` | **Pro Tier**: `${pricing.pro_monthly_usd:.2f}/mo` | **Enterprise Tier**: `${pricing.enterprise_monthly_usd:.2f}/mo`")
        md.append(f"- **Projected MRR**: `${pricing.mrr_usd:,.2f}/mo`")
        md.append(f"- **Projected ARR**: `${pricing.arr_usd:,.2f}/yr`")
        md.append(f"- **Estimated Break-Even Timeline**: `{pricing.break_even_months} Months`")
        md.append("")

        md.append("## 5. ROI & Financial Profitability Metrics")
        md.append(f"- **Required Capital Investment**: `${roi.investment_required_usd:,.2f}`")
        md.append(f"- **Year 1 Gross Revenue**: `${roi.year_1_revenue_usd:,.2f}`")
        md.append(f"- **Net Profit Margin**: `{roi.profit_margin_percentage:.1f}%`")
        md.append(f"- **Payback Period**: `{roi.payback_period_months} Months`")
        md.append("")

        md.append("## 6. Strategic Economic Recommendations")
        md.append(f"**Reasoning**: {decision.reasoning}")
        md.append("- **Strategic Action Roadmap**:")
        for action in decision.strategic_actions:
            md.append(f"  - ✓ {action}")
        md.append("")

        return "\n".join(md)
