# tests/test_factory_company.py
"""Comprehensive Test Suite for Universal AI Software Factory v0.20.2 - Autonomous Software Engineering Company."""

import sys
import unittest
from pathlib import Path

# Add factory-company & factory-engineering to sys.path
workspace_dir = Path(__file__).resolve().parent.parent
company_dir = workspace_dir / "factory-company"
engineering_dir = workspace_dir / "factory-engineering"

if str(company_dir) not in sys.path:
    sys.path.insert(0, str(company_dir))
if str(engineering_dir) not in sys.path:
    sys.path.insert(0, str(engineering_dir))
if str(workspace_dir) not in sys.path:
    sys.path.insert(0, str(workspace_dir))

from company_engine import CompanyEngine
from company_executive import ExecutiveBoard
from company_strategy import StrategyEngine
from company_product import ProductDiscovery
from company_planning import CompanyPlanner
from company_knowledge import CompanyKnowledgeEngine
from company_teams import TeamEngine
from company_economy import CompanyEconomy
from company_simulation import DigitalTwinSimulator
from company_governance import GovernanceFramework
from company_modes import ExecutionModesManager, CompanyModeType


class TestFactoryCompany(unittest.TestCase):

    def test_executive_board(self):
        board = ExecutiveBoard()
        summary = board.get_board_summary()
        self.assertEqual(summary["total_executives"], 9)

        proposal = board.evaluate_project_proposal("Mishkat", "AI Quran learning platform", estimated_budget=150.0)
        self.assertTrue(proposal["approved"])
        self.assertGreaterEqual(proposal["approval_ratio"], 70.0)

    def test_strategy_engine(self):
        strat = StrategyEngine()
        report = strat.analyze_business_idea("Mishkat", "AI Quran learning platform")
        self.assertGreater(report.commercial_viability_score, 90.0)
        self.assertIn("starter_tier_usd", report.pricing_strategy)
        self.assertEqual(len(report.customer_personas), 2)

    def test_product_discovery(self):
        pd = ProductDiscovery()
        doc = pd.discover_product("Mishkat", "AI Quran learning platform")
        self.assertGreater(len(doc.mvp_scope), 0)
        self.assertGreater(len(doc.acceptance_criteria), 0)
        self.assertEqual(doc.prd_summary["version"], "1.0.0")

    def test_company_planner(self):
        planner = CompanyPlanner()
        plan = planner.create_master_plan("Mishkat", {"scope": "Full Stack"})
        self.assertEqual(len(plan.epics), 5)
        self.assertEqual(len(plan.milestones), 4)
        self.assertEqual(plan.target_completion_days, 18)

    def test_company_knowledge(self):
        ck = CompanyKnowledgeEngine()
        entry = ck.record_learning("PATTERN", "Redis Caching", "Pre-generating Redis cache layer reduces API latency.")
        self.assertEqual(entry.category, "PATTERN")

        imp = ck.improve_company_standards({"project_name": "Mishkat"})
        self.assertEqual(imp["status"], "COMPANY_KNOWLEDGE_UPDATED")
        self.assertEqual(imp["new_patterns_added"], 3)

    def test_team_engine(self):
        te = TeamEngine()
        teams = te.generate_project_teams(complexity="MEDIUM")
        self.assertEqual(len(teams), 10)

        bid = te.submit_task_bid("task-101", ["Backend API Microservices"])
        self.assertGreater(bid.confidence_score, 0.8)
        self.assertEqual(bid.team_id, "team-backend-team")

    def test_company_economy(self):
        ce = CompanyEconomy()
        forecast = ce.generate_financial_forecast(estimated_ai_cost=32.0, estimated_dev_hours=160.0)
        self.assertEqual(forecast.developer_cost_saved_usd, 16000.0)
        self.assertGreater(forecast.net_founder_profit_usd, 15000.0)
        self.assertGreater(forecast.projected_annual_arr_usd, 20000.0)

    def test_digital_twin_simulator(self):
        dt = DigitalTwinSimulator()
        res = dt.run_digital_twin_simulation("Mishkat", {"scope": "MVP"}, complexity="MEDIUM")
        self.assertTrue(res.simulation_passed)
        self.assertGreaterEqual(res.probability_of_success, 90.0)
        self.assertGreater(len(res.team_bottlenecks), 0)

    def test_governance_framework(self):
        gf = GovernanceFramework()
        clearance = gf.run_governance_review("Mishkat", {"scope": "Complete"})
        self.assertTrue(clearance["governance_cleared"])
        self.assertEqual(clearance["approved_boards"], 7)
        self.assertTrue(gf.is_cleared_for_release("Mishkat"))

    def test_execution_modes_manager(self):
        em = ExecutionModesManager()
        profile = em.set_mode(CompanyModeType.FOUNDER)
        self.assertEqual(profile.mode, CompanyModeType.FOUNDER)
        self.assertEqual(profile.speed_factor, 2.0)

        profile_ent = em.set_mode(CompanyModeType.ENTERPRISE)
        self.assertEqual(profile_ent.mode, CompanyModeType.ENTERPRISE)
        self.assertTrue(profile_ent.strict_approvals)

    def test_company_engine_master_flow(self):
        engine = CompanyEngine()
        engine.set_execution_mode(CompanyModeType.FOUNDER)

        result = engine.launch_company_vision(
            project_name="Mishkat",
            business_vision="AI Quran learning platform",
            complexity="MEDIUM"
        )

        self.assertEqual(result["status"], "COMPANY_PRODUCT_DELIVERED")
        self.assertTrue(result["executive_approval"])
        self.assertTrue(result["simulation_passed"])
        self.assertTrue(result["governance_cleared"])
        self.assertGreater(result["net_founder_profit_usd"], 10000.0)

        dashboard = engine.get_company_dashboard()
        self.assertEqual(dashboard["company_name"], "Autonomous AI Software Factory Inc.")
        self.assertEqual(dashboard["active_projects_count"], 1)
        self.assertEqual(dashboard["governance_status"], "ALL_BOARDS_ACTIVE")


if __name__ == "__main__":
    unittest.main()
