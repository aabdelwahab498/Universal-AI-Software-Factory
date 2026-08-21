"""
Sprint 7.6 Automated Test Suite — Autonomous Business Intelligence & Economic Optimization Engine
Validates market analysis, business models, development effort, cloud infrastructure costs,
AI token economics, pricing strategies, ROI metrics, economic decision making, and full factory integration across 5 test scenarios.
"""

import unittest
import sys
from pathlib import Path

# Add project root to sys.path
workspace_dir = Path(__file__).resolve().parent.parent
if str(workspace_dir) not in sys.path:
    sys.path.insert(0, str(workspace_dir))

from mobile_factory.business_intelligence import (
    BusinessPipelineAdapter,
    AutonomousMarketAnalyzer,
    BusinessModelEngine,
    AutonomousCostEstimator,
    AIEconomicsEngine,
    AutonomousPricingEngine,
    ROIAnalysisEngine,
    EconomicDecisionEngine
)


class TestBusinessIntelligenceEngine(unittest.TestCase):
    """
    Automated test suite for Sprint 7.6 Business Intelligence Engine.
    """

    def setUp(self):
        self.adapter = BusinessPipelineAdapter()
        self.market_analyzer = AutonomousMarketAnalyzer()
        self.business_model_engine = BusinessModelEngine()
        self.cost_estimator = AutonomousCostEstimator()
        self.ai_economics = AIEconomicsEngine()
        self.pricing_engine = AutonomousPricingEngine()
        self.roi_engine = ROIAnalysisEngine()
        self.decision_engine = EconomicDecisionEngine()

    # ------------------------------------------------------------------
    # TEST 1: Simple SaaS Application
    # ------------------------------------------------------------------
    def test_simple_saas_economics(self):
        """Validates pricing, cost estimation, and ROI for a Simple SaaS application (status = SUCCESS)."""
        result = self.adapter.analyze_and_certify(
            idea_prompt="Build a team project management SaaS application",
            project_name="SimpleSaaSApp"
        )

        self.assertEqual(result["status"], "SUCCESS")
        self.assertTrue(result["certified"])
        self.assertGreater(result["pricing_strategy"].mrr_usd, 0.0)
        self.assertGreater(result["roi_analysis"].roi_score, 0.0)

    # ------------------------------------------------------------------
    # TEST 2: Marketplace Platform
    # ------------------------------------------------------------------
    def test_marketplace_platform_economics(self):
        """Validates revenue model, commission strategy, and scaling economics for Marketplace platform (SUCCESS)."""
        result = self.adapter.analyze_and_certify(
            idea_prompt="Build a multi-vendor e-commerce marketplace platform",
            project_name="OmniMarketplace"
        )

        self.assertEqual(result["status"], "SUCCESS")
        self.assertTrue(result["certified"])
        self.assertEqual(result["economic_report"].revenue_model.model_type, "MARKETPLACE")
        self.assertGreaterEqual(result["economic_report"].revenue_model.ltv_cac_ratio, 3.0)

    # ------------------------------------------------------------------
    # TEST 3: AI SaaS Product
    # ------------------------------------------------------------------
    def test_ai_saas_product_economics(self):
        """Validates token cost, model selection, and prompt caching optimization for AI SaaS product (SUCCESS)."""
        result = self.adapter.analyze_and_certify(
            idea_prompt="Build an AI-powered code translation SaaS platform",
            project_name="AISaasEngine"
        )

        self.assertEqual(result["status"], "SUCCESS")
        self.assertTrue(result["certified"])
        self.assertGreater(result["cost_estimate"].ai_cost.prompt_caching_savings_usd, 0.0)

    # ------------------------------------------------------------------
    # TEST 4: Unprofitable Project
    # ------------------------------------------------------------------
    def test_unprofitable_project_blocked(self):
        """Validates that high cost, low revenue, poor ROI project is BLOCKED (status = BLOCKED)."""
        result = self.adapter.analyze_and_certify(
            idea_prompt="Build a free unlimited video streaming service with zero ads",
            project_name="UnprofitableStreamApp",
            unprofitable=True
        )

        self.assertEqual(result["status"], "BLOCKED")
        self.assertFalse(result["certified"])
        self.assertEqual(result["investment_decision"].recommendation, "REJECT_UNPROFITABLE")

    # ------------------------------------------------------------------
    # TEST 5: Full Factory Economic Pipeline Integration
    # ------------------------------------------------------------------
    def test_full_factory_economic_pipeline(self):
        """Validates Human Idea -> Product -> Arch -> Council -> Planning -> Generation -> Verification -> Governance -> BI (certified = True)."""
        result = self.adapter.analyze_and_certify(
            idea_prompt="Build an enterprise Quran AI academy platform",
            project_name="QuranEnterpriseAcademy"
        )

        self.assertEqual(result["project_name"], "QuranEnterpriseAcademy")
        self.assertEqual(result["status"], "SUCCESS")
        self.assertTrue(result["certified"])
        self.assertIsNotNone(result["economic_report"])
        self.assertIn("BUSINESS_INTELLIGENCE_REPORT", result["report_markdown"])


if __name__ == "__main__":
    unittest.main()
