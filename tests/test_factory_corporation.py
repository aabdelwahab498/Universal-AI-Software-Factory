# tests/test_factory_corporation.py
"""Comprehensive Test Suite for Universal AI Software Factory v0.20.3 - Autonomous AI Corporation Kernel."""

import sys
import unittest
from pathlib import Path

# Add factory-corporation, factory-company & factory-engineering to sys.path
workspace_dir = Path(__file__).resolve().parent.parent
corp_dir = workspace_dir / "factory-corporation"
company_dir = workspace_dir / "factory-company"
engineering_dir = workspace_dir / "factory-engineering"

if str(corp_dir) not in sys.path:
    sys.path.insert(0, str(corp_dir))
if str(company_dir) not in sys.path:
    sys.path.insert(0, str(company_dir))
if str(engineering_dir) not in sys.path:
    sys.path.insert(0, str(engineering_dir))
if str(workspace_dir) not in sys.path:
    sys.path.insert(0, str(workspace_dir))

from corporation_kernel import CorporationKernel
from corporate_executive import CorporateExecutiveCouncil
from corporate_brain import CorporateBrain
from corporate_decision import CorporateDecisionEngine
from corporate_simulation import CorporateDigitalTwin
from corporate_economy import CorporateEconomy
from corporate_evolution import CorporateKnowledgeEvolution
from corporate_companies import MultiCompanyEngine
from corporate_market import CorporateMarketIntelligence
from corporate_portfolio import CorporatePortfolio
from corporate_security import CorporateSecurity
from corporate_observability import CorporateObservability
from corporate_api import CorporateAPI
from corporate_plugins import CorporatePluginPlatform


class TestFactoryCorporation(unittest.TestCase):

    def test_executive_council(self):
        council = CorporateExecutiveCouncil()
        summary = council.get_council_summary()
        self.assertEqual(summary["total_csuite_members"], 12)

        evaluation = council.evaluate_corporate_strategy(
            "Mishkat AI Corp",
            {"vision": "EdTech AI", "budget_cap_usd": 25000.0}
        )
        self.assertTrue(evaluation["consensus_cleared"])
        self.assertGreaterEqual(evaluation["consensus_ratio_percent"], 75.0)

    def test_corporate_brain(self):
        brain = CorporateBrain()
        summary = brain.get_brain_summary()
        self.assertEqual(summary["status"], "CORPORATE_BRAIN_ONLINE")
        self.assertGreater(summary["total_brain_records"], 0)

        results = brain.query_brain("architecture")
        self.assertGreater(len(results), 0)

    def test_corporate_decision_engine(self):
        cde = CorporateDecisionEngine()
        rec = cde.execute_decision_pipeline("Mishkat Initiative", "Automate Quranic voice analytics")
        self.assertTrue(rec.approved)
        self.assertEqual(rec.consensus_score, 98.0)
        self.assertIn("Kubernetes", rec.rollback_strategy)

    def test_corporate_digital_twin(self):
        dt = CorporateDigitalTwin()
        res = dt.simulate_corporate_initiative("Mishkat AI Corp", {"complexity": "MEDIUM"})
        self.assertTrue(res.passed_pre_execution_check)
        self.assertIn("best", res.scenarios)
        self.assertIn("expected", res.scenarios)
        self.assertIn("worst", res.scenarios)

    def test_corporate_economy(self):
        ce = CorporateEconomy()
        forecast = ce.calculate_corporate_financials(active_companies_count=2, monthly_ai_spend=100.0)
        self.assertGreater(forecast.months_24_arr_usd, forecast.months_12_arr_usd)
        self.assertGreater(forecast.gross_margin_percent, 80.0)

    def test_corporate_knowledge_evolution(self):
        cke = CorporateKnowledgeEvolution()
        report = cke.execute_postmortem_evolution("Mishkat AI Corp", {"status": "DELIVERED"})
        self.assertEqual(report.system_upgrade_status, "CORPORATE_PATTERNS_EVOLVED")
        self.assertGreater(len(report.lessons_learned), 0)

    def test_multi_company_engine(self):
        mc = MultiCompanyEngine()
        companies = mc.list_companies()
        self.assertEqual(len(companies), 3)

        new_comp = mc.register_company("MedTech AI", "MedTech", "HIPAA Intake System", 30000.0)
        self.assertEqual(new_comp.name, "MedTech AI")
        self.assertEqual(len(mc.list_companies()), 4)

    def test_corporate_market_intelligence(self):
        cmi = CorporateMarketIntelligence()
        opps = cmi.discover_market_opportunities()
        self.assertEqual(len(opps), 2)
        trends = cmi.get_technology_trends()
        self.assertIn("FastAPI", trends["trending_frameworks"])

    def test_corporate_portfolio(self):
        cp = CorporatePortfolio()
        sdks = cp.list_portfolio_by_type("SDK")
        self.assertGreater(len(sdks), 0)

    def test_corporate_security(self):
        cs = CorporateSecurity()
        audit = cs.perform_corporate_security_audit("Mishkat AI Corp")
        self.assertEqual(audit.compliance_score, 100.0)
        self.assertEqual(audit.zero_trust_status, "ENFORCED")

    def test_corporate_observability(self):
        co = CorporateObservability()
        snap = co.capture_snapshot()
        self.assertGreater(snap.corporate_health_index, 90.0)

    def test_corporate_api_and_plugin_platform(self):
        kernel = CorporationKernel()
        kernel.boot()
        api = CorporateAPI(kernel)

        status = api.get_corporation_status()
        self.assertEqual(status["status"], "CORPORATION_KERNEL_ONLINE")

        plugins = CorporatePluginPlatform()
        registered = plugins.register_provider("ECONOMY", "custom-economy", "Custom Econ", None)
        self.assertTrue(registered)

    def test_corporation_kernel_master_initiative_flow(self):
        kernel = CorporationKernel()
        kernel.boot()

        result = kernel.launch_corporate_initiative(
            company_name="Mishkat AI Corp",
            business_vision="AI Quran learning & voice analytics platform",
            industry_domain="EdTech Products",
            complexity="MEDIUM"
        )

        self.assertEqual(result["status"], "CORPORATE_INITIATIVE_DELIVERED")
        self.assertTrue(result["council_cleared"])
        self.assertTrue(result["simulation_passed"])
        self.assertTrue(result["security_cleared"])
        self.assertGreater(result["arr_24_months_usd"], 100000.0)

        dashboard = kernel.get_corporate_dashboard()
        self.assertEqual(dashboard["corporation_name"], "Universal AI Software Factory Corporation")
        self.assertEqual(dashboard["corporate_health_index"], 99.9)


if __name__ == "__main__":
    unittest.main()
