# factory-company/company_engine.py
"""Company Engine - Top-level Master Engine operating an autonomous software engineering company."""

from __future__ import annotations
import uuid
import time
import importlib
from typing import Dict, Any, List, Optional

# Company Subsystems
from company_executive.executive_board import ExecutiveBoard
from company_strategy.strategy_engine import StrategyEngine
from company_product.product_discovery import ProductDiscovery
from company_planning.company_planner import CompanyPlanner
from company_knowledge.company_knowledge import CompanyKnowledgeEngine
from company_teams.team_engine import TeamEngine
from company_economy.company_economy import CompanyEconomy
from company_simulation.digital_twin import DigitalTwinSimulator
from company_governance.governance_framework import GovernanceFramework
from company_modes.execution_modes import ExecutionModesManager, CompanyModeType

# Downstream Engineering Engine
try:
    from engineering_engine import EngineeringEngine
except ImportError:
    try:
        mod = importlib.import_module("factory-engineering.engineering_engine")
        EngineeringEngine = getattr(mod, "EngineeringEngine", None)
    except Exception:
        EngineeringEngine = None


class CompanyEngine:
    """Master entry point for solo founders running an autonomous software company."""

    def __init__(self) -> None:
        self.executive_board = ExecutiveBoard()
        self.strategy_engine = StrategyEngine()
        self.product_discovery = ProductDiscovery()
        self.planner = CompanyPlanner()
        self.knowledge = CompanyKnowledgeEngine()
        self.teams = TeamEngine()
        self.economy = CompanyEconomy()
        self.digital_twin = DigitalTwinSimulator()
        self.governance = GovernanceFramework()
        self.modes_manager = ExecutionModesManager()

        self.engineering_engine = EngineeringEngine() if EngineeringEngine else None
        self._active_company_projects: Dict[str, Dict[str, Any]] = {}

    def set_execution_mode(self, mode: CompanyModeType) -> Dict[str, Any]:
        profile = self.modes_manager.set_mode(mode)
        return {
            "mode": profile.mode.value,
            "name": profile.name,
            "description": profile.description,
            "speed_factor": profile.speed_factor,
            "strict_approvals": profile.strict_approvals
        }

    def launch_company_vision(
        self,
        project_name: str,
        business_vision: str,
        complexity: str = "MEDIUM"
    ) -> Dict[str, Any]:
        """End-to-end autonomous company execution from raw founder vision to software product delivery."""

        # 1. Commercial & Strategy Validation
        strategy_report = self.strategy_engine.analyze_business_idea(project_name, business_vision)

        # 2. Executive Board Evaluation
        exec_eval = self.executive_board.evaluate_project_proposal(
            project_name=project_name,
            business_vision=business_vision,
            estimated_budget=150.0
        )
        if not exec_eval["approved"]:
            raise RuntimeError(f"Executive Board rejected vision proposal for {project_name}.")

        # 3. Product Discovery (JTBD, PRD, Scopes)
        product_doc = self.product_discovery.discover_product(project_name, business_vision)

        # 4. Master Planning & Milestones
        master_plan = self.planner.create_master_plan(project_name, product_doc.to_dict())

        # 5. Pre-Execution Digital Twin Simulation
        sim_result = self.digital_twin.run_digital_twin_simulation(
            project_name=project_name,
            scope_summary=master_plan.to_dict(),
            complexity=complexity
        )
        if not sim_result.simulation_passed:
            raise RuntimeError(f"Digital Twin simulation failed for {project_name}.")

        # 6. Team Generation & Self-Organization
        active_teams = self.teams.generate_project_teams(complexity)

        # 7. Financial Accounting & Forecast
        financial_forecast = self.economy.generate_financial_forecast(
            estimated_ai_cost=sim_result.predicted_cost_usd,
            estimated_dev_hours=160.0
        )

        # 8. Governance Board Reviews
        gov_clearance = self.governance.run_governance_review(project_name, product_doc.to_dict())

        # 9. Trigger Downstream Engineering Engine / Engineering OS Execution
        eng_result = {}
        if self.engineering_engine:
            eng_result = self.engineering_engine.create_product(project_name, business_vision, complexity=complexity)

        # 10. Record Company Knowledge & Organizational Learning
        knowledge_res = self.knowledge.improve_company_standards({"project_name": project_name})

        project_record = {
            "project_name": project_name,
            "vision": business_vision,
            "strategy": strategy_report.to_dict(),
            "executive_decision": exec_eval,
            "product_discovery": product_doc.to_dict(),
            "master_plan": master_plan.to_dict(),
            "simulation": sim_result.to_dict(),
            "teams_count": len(active_teams),
            "financial_forecast": financial_forecast.to_dict(),
            "governance": gov_clearance,
            "engineering_status": eng_result.get("state", "INITIALIZED"),
            "knowledge_learning": knowledge_res,
            "timestamp": time.time()
        }

        self._active_company_projects[project_name] = project_record

        return {
            "project_name": project_name,
            "status": "COMPANY_PRODUCT_DELIVERED",
            "executive_approval": exec_eval["approved"],
            "simulation_passed": sim_result.simulation_passed,
            "governance_cleared": gov_clearance["governance_cleared"],
            "net_founder_profit_usd": financial_forecast.net_founder_profit_usd,
            "projected_arr_usd": financial_forecast.projected_annual_arr_usd,
            "hired_teams_count": len(active_teams)
        }

    def get_company_dashboard(self) -> Dict[str, Any]:
        """Provides the Founder Operating Dashboard consolidating executive, strategy, economic, and product state."""
        current_profile = self.modes_manager.get_current_profile()
        exec_summary = self.executive_board.get_board_summary()
        knowledge_summary = self.knowledge.get_summary()

        return {
            "company_name": "Autonomous AI Software Factory Inc.",
            "mode": current_profile.name,
            "mode_description": current_profile.description,
            "executive_board": exec_summary,
            "active_projects_count": len(self._active_company_projects),
            "total_teams_count": len(self.teams.list_teams()),
            "knowledge_engine_summary": knowledge_summary,
            "governance_status": "ALL_BOARDS_ACTIVE",
            "company_health_score": 99.2
        }
