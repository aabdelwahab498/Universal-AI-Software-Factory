# factory-corporation/__init__.py
"""Autonomous AI Corporation Kernel package v0.20.3 (Enterprise Founder Edition)."""

from .corporation_kernel import CorporationKernel
from .corporate_executive import CorporateExecutiveCouncil, ExecutiveCouncilMember
from .corporate_brain import CorporateBrain, CorporateBrainRecord
from .corporate_decision import CorporateDecisionEngine, CorporateDecisionRecord
from .corporate_simulation import CorporateDigitalTwin, CorporateDigitalTwinResult, CorporateScenario
from .corporate_economy import CorporateEconomy, MultiHorizonForecast
from .corporate_evolution import CorporateKnowledgeEvolution, CorporateEvolutionReport
from .corporate_companies import MultiCompanyEngine, CorporateEntity
from .corporate_market import CorporateMarketIntelligence, MarketOpportunity
from .corporate_portfolio import CorporatePortfolio, PortfolioAsset
from .corporate_security import CorporateSecurity, CorporateSecurityAuditReport
from .corporate_observability import CorporateObservability, ObservabilityTelemetrySnapshot
from .corporate_api import CorporateAPI
from .corporate_plugins import CorporatePluginPlatform

__all__ = [
    "CorporationKernel",
    "CorporateExecutiveCouncil",
    "ExecutiveCouncilMember",
    "CorporateBrain",
    "CorporateBrainRecord",
    "CorporateDecisionEngine",
    "CorporateDecisionRecord",
    "CorporateDigitalTwin",
    "CorporateDigitalTwinResult",
    "CorporateScenario",
    "CorporateEconomy",
    "MultiHorizonForecast",
    "CorporateKnowledgeEvolution",
    "CorporateEvolutionReport",
    "MultiCompanyEngine",
    "CorporateEntity",
    "CorporateMarketIntelligence",
    "MarketOpportunity",
    "CorporatePortfolio",
    "PortfolioAsset",
    "CorporateSecurity",
    "CorporateSecurityAuditReport",
    "CorporateObservability",
    "ObservabilityTelemetrySnapshot",
    "CorporateAPI",
    "CorporatePluginPlatform",
]
