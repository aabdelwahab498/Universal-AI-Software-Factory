"""
Business Intelligence Models (v1.0.0)
Defines BusinessRequirement, MarketAnalysis, CustomerSegment, RevenueModel, PricingStrategy,
CostEstimate, DevelopmentCost, InfrastructureCost, AIOperationalCost, ROIAnalysis, BusinessRisk,
InvestmentDecision, and EconomicReport dataclasses.
"""

from __future__ import annotations
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional


@dataclass
class BusinessRequirement:
    """Business feasibility requirement and target financial goal."""
    product_name: str
    target_users: int
    expected_mrr: float
    target_payback_months: int = 12
    max_budget: float = 100000.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "product_name": self.product_name,
            "target_users": self.target_users,
            "expected_mrr": self.expected_mrr,
            "target_payback_months": self.target_payback_months,
            "max_budget": self.max_budget
        }


@dataclass
class CustomerSegment:
    """Customer target demographic and willingness to pay."""
    segment_name: str
    target_count: int
    willingness_to_pay_monthly: float
    key_needs: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "segment_name": self.segment_name,
            "target_count": self.target_count,
            "willingness_to_pay_monthly": self.willingness_to_pay_monthly,
            "key_needs": self.key_needs
        }


@dataclass
class MarketAnalysis:
    """Market size, TAM/SAM/SOM, competition, and opportunity score."""
    tam_usd: float  # Total Addressable Market
    sam_usd: float  # Serviceable Addressable Market
    som_usd: float  # Serviceable Obtainable Market
    competitors: List[str] = field(default_factory=list)
    market_opportunity_score: float = 85.0
    growth_cagr_percentage: float = 15.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "tam_usd": self.tam_usd,
            "sam_usd": self.sam_usd,
            "som_usd": self.som_usd,
            "competitors": self.competitors,
            "market_opportunity_score": self.market_opportunity_score,
            "growth_cagr_percentage": self.growth_cagr_percentage
        }


@dataclass
class RevenueModel:
    """Monetization strategy and customer economics."""
    model_type: str  # SAAS, SUBSCRIPTION, MARKETPLACE, ENTERPRISE, FREEMIUM
    primary_revenue_stream: str
    cac_usd: float  # Customer Acquisition Cost
    ltv_usd: float  # Customer Lifetime Value
    ltv_cac_ratio: float
    churn_rate_monthly: float = 2.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "model_type": self.model_type,
            "primary_revenue_stream": self.primary_revenue_stream,
            "cac_usd": self.cac_usd,
            "ltv_usd": self.ltv_usd,
            "ltv_cac_ratio": self.ltv_cac_ratio,
            "churn_rate_monthly": self.churn_rate_monthly
        }


@dataclass
class PricingStrategy:
    """Multi-tier pricing strategy and revenue projections."""
    basic_monthly_usd: float
    pro_monthly_usd: float
    enterprise_monthly_usd: float
    mrr_usd: float  # Monthly Recurring Revenue
    arr_usd: float  # Annual Recurring Revenue
    break_even_months: int

    def to_dict(self) -> Dict[str, Any]:
        return {
            "basic_monthly_usd": self.basic_monthly_usd,
            "pro_monthly_usd": self.pro_monthly_usd,
            "enterprise_monthly_usd": self.enterprise_monthly_usd,
            "mrr_usd": self.mrr_usd,
            "arr_usd": self.arr_usd,
            "break_even_months": self.break_even_months
        }


@dataclass
class DevelopmentCost:
    """Software development engineering cost breakdown."""
    frontend_effort_usd: float
    backend_effort_usd: float
    mobile_effort_usd: float
    ai_effort_usd: float
    qa_effort_usd: float
    devops_effort_usd: float
    total_development_cost_usd: float

    def to_dict(self) -> Dict[str, Any]:
        return {
            "frontend_effort_usd": self.frontend_effort_usd,
            "backend_effort_usd": self.backend_effort_usd,
            "mobile_effort_usd": self.mobile_effort_usd,
            "ai_effort_usd": self.ai_effort_usd,
            "qa_effort_usd": self.qa_effort_usd,
            "devops_effort_usd": self.devops_effort_usd,
            "total_development_cost_usd": self.total_development_cost_usd
        }


@dataclass
class InfrastructureCost:
    """Monthly cloud infrastructure hosting cost breakdown."""
    cloud_compute_usd: float
    database_usd: float
    storage_usd: float
    monitoring_usd: float
    total_monthly_infrastructure_usd: float

    def to_dict(self) -> Dict[str, Any]:
        return {
            "cloud_compute_usd": self.cloud_compute_usd,
            "database_usd": self.database_usd,
            "storage_usd": self.storage_usd,
            "monitoring_usd": self.monitoring_usd,
            "total_monthly_infrastructure_usd": self.total_monthly_infrastructure_usd
        }


@dataclass
class AIOperationalCost:
    """Monthly AI inference and operational cost breakdown."""
    llm_token_cost_usd: float
    embedding_storage_usd: float
    vector_db_cost_usd: float
    prompt_caching_savings_usd: float
    total_monthly_ai_cost_usd: float

    def to_dict(self) -> Dict[str, Any]:
        return {
            "llm_token_cost_usd": self.llm_token_cost_usd,
            "embedding_storage_usd": self.embedding_storage_usd,
            "vector_db_cost_usd": self.vector_db_cost_usd,
            "prompt_caching_savings_usd": self.prompt_caching_savings_usd,
            "total_monthly_ai_cost_usd": self.total_monthly_ai_cost_usd
        }


@dataclass
class CostEstimate:
    """Complete project cost model combining dev, infra, and AI operational costs."""
    development_cost: DevelopmentCost
    infrastructure_cost: InfrastructureCost
    ai_cost: AIOperationalCost
    total_upfront_cost_usd: float
    total_monthly_operational_usd: float

    def to_dict(self) -> Dict[str, Any]:
        return {
            "total_upfront_cost_usd": self.total_upfront_cost_usd,
            "total_monthly_operational_usd": self.total_monthly_operational_usd,
            "development_cost": self.development_cost.to_dict(),
            "infrastructure_cost": self.infrastructure_cost.to_dict(),
            "ai_cost": self.ai_cost.to_dict()
        }


@dataclass
class ROIAnalysis:
    """Return on Investment (ROI) and payback analysis."""
    investment_required_usd: float
    year_1_revenue_usd: float
    payback_period_months: int
    profit_margin_percentage: float
    roi_score: float

    def to_dict(self) -> Dict[str, Any]:
        return {
            "investment_required_usd": self.investment_required_usd,
            "year_1_revenue_usd": self.year_1_revenue_usd,
            "payback_period_months": self.payback_period_months,
            "profit_margin_percentage": self.profit_margin_percentage,
            "roi_score": self.roi_score
        }


@dataclass
class BusinessRisk:
    """Business risk and financial impact record."""
    risk_title: str
    probability: str  # LOW, MEDIUM, HIGH
    financial_impact_usd: float
    mitigation_strategy: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "risk_title": self.risk_title,
            "probability": self.probability,
            "financial_impact_usd": self.financial_impact_usd,
            "mitigation_strategy": self.mitigation_strategy
        }


@dataclass
class InvestmentDecision:
    """Final investment decision and strategic economic recommendations."""
    decision_id: str
    recommendation: str  # PROCEED, BUILD_MVP_FIRST, REDUCE_AI_COST, REJECT_UNPROFITABLE
    reasoning: str
    approved: bool
    strategic_actions: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "decision_id": self.decision_id,
            "recommendation": self.recommendation,
            "reasoning": self.reasoning,
            "approved": self.approved,
            "strategic_actions": self.strategic_actions
        }


@dataclass
class EconomicReport:
    """Master Business Intelligence & Economic Optimization Report."""
    product_name: str
    market_analysis: MarketAnalysis
    revenue_model: RevenueModel
    pricing_strategy: PricingStrategy
    cost_estimate: CostEstimate
    roi_analysis: ROIAnalysis
    investment_decision: InvestmentDecision
    economic_risks: List[BusinessRisk] = field(default_factory=list)
    quality_passed: bool = True
    generated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "product_name": self.product_name,
            "market_opportunity_score": self.market_analysis.market_opportunity_score,
            "total_upfront_cost_usd": self.cost_estimate.total_upfront_cost_usd,
            "mrr_usd": self.pricing_strategy.mrr_usd,
            "roi_score": self.roi_analysis.roi_score,
            "recommendation": self.investment_decision.recommendation,
            "approved": self.investment_decision.approved,
            "generated_at": self.generated_at
        }
