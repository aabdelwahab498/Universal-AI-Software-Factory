# factory-company/__init__.py
"""Autonomous Software Engineering Company package v0.20.2 (Founder Edition)."""

from .company_engine import CompanyEngine
from .company_executive import ExecutiveBoard, ExecutiveRole
from .company_strategy import StrategyEngine, StrategicAnalysisReport
from .company_product import ProductDiscovery, ProductDiscoveryDocument
from .company_planning import CompanyPlanner, MasterCompanyPlan, Milestone
from .company_knowledge import CompanyKnowledgeEngine, LearningEntry
from .company_teams import TeamEngine, VirtualTeam, TaskBid
from .company_economy import CompanyEconomy, FinancialForecastReport
from .company_simulation import DigitalTwinSimulator, DigitalTwinSimulationResult
from .company_governance import GovernanceFramework, BoardApproval
from .company_modes import ExecutionModesManager, CompanyModeType, ModeProfile

__all__ = [
    "CompanyEngine",
    "ExecutiveBoard",
    "ExecutiveRole",
    "StrategyEngine",
    "StrategicAnalysisReport",
    "ProductDiscovery",
    "ProductDiscoveryDocument",
    "CompanyPlanner",
    "MasterCompanyPlan",
    "Milestone",
    "CompanyKnowledgeEngine",
    "LearningEntry",
    "TeamEngine",
    "VirtualTeam",
    "TaskBid",
    "CompanyEconomy",
    "FinancialForecastReport",
    "DigitalTwinSimulator",
    "DigitalTwinSimulationResult",
    "GovernanceFramework",
    "BoardApproval",
    "ExecutionModesManager",
    "CompanyModeType",
    "ModeProfile",
]
