"""
Unit Tests for Autonomous Digital Twin & Simulation Engine (v1.0.0)
Validates virtual project modeling, multi-agent council simulation, failure injection & auto-recovery,
infrastructure load, economic forecasting, scaling to 10M users, and full factory integration pipeline.
"""

import unittest
from mobile_factory.digital_twin.models import (
    DigitalTwin, SimulationScenario, FailureScenario, FailureType, RecoveryStrategy
)
from mobile_factory.digital_twin.twin_builder import DigitalTwinBuilder
from mobile_factory.digital_twin.project_simulator import ProjectSimulator
from mobile_factory.digital_twin.architecture_simulator import ArchitectureSimulator
from mobile_factory.digital_twin.business_simulator import BusinessSimulator
from mobile_factory.digital_twin.infrastructure_simulator import InfrastructureSimulator
from mobile_factory.digital_twin.ai_agent_simulator import AIAgentSimulator
from mobile_factory.digital_twin.failure_engine import FailureEngine
from mobile_factory.digital_twin.recovery_engine import RecoveryEngine
from mobile_factory.digital_twin.optimization_engine import OptimizationEngine
from mobile_factory.digital_twin.prediction_engine import PredictionEngine
from mobile_factory.digital_twin.visualization_engine import VisualizationEngine
from mobile_factory.digital_twin.report_builder import DigitalTwinReportBuilder
from mobile_factory.digital_twin.pipeline_adapter import DigitalTwinPipelineAdapter


class TestDigitalTwinEngine(unittest.TestCase):
    """
    Test suite for Digital Twin Engine capabilities and minimum required scenarios.
    """

    def setUp(self):
        self.adapter = DigitalTwinPipelineAdapter()
        self.builder = DigitalTwinBuilder()

    def test_1_simple_crud_simulation(self):
        """
        Test 1: Simple CRUD App Simulation.
        Verifies baseline twin creation, simulation execution, and successful certification.
        """
        res = self.adapter.simulate_and_certify(
            idea_prompt="Build a simple Todo Task Management CRUD application.",
            project_name="SimpleTodoApp",
            security_level="STANDARD",
            architecture_type="MONOLITH",
            target_concurrent_users=500
        )
        
        self.assertIsNotNone(res["digital_twin"])
        self.assertEqual(res["digital_twin"].project_name, "SimpleTodoApp")
        self.assertTrue(res["is_certified"])
        self.assertIn("DIGITAL TWIN & PREDICTIVE SIMULATION REPORT", res["markdown_report"])
        self.assertLess(res["architecture_simulation"].latency_p99_ms, 200.0)

    def test_2_marketplace_simulation(self):
        """
        Test 2: Marketplace Platform Simulation.
        Verifies multi-service architecture simulation, high concurrency handling, and payment flow resilience.
        """
        res = self.adapter.simulate_and_certify(
            idea_prompt="Build an online multi-vendor e-commerce marketplace with real-time bidding.",
            project_name="GlobalMarketplace",
            security_level="HIGH",
            architecture_type="MICROSERVICES",
            target_concurrent_users=50000
        )
        
        self.assertTrue(res["is_certified"])
        self.assertGreaterEqual(res["infrastructure_simulation"].kubernetes_pods_count, 10)
        self.assertGreater(res["economic_simulation"].mrr, 100000.0)
        self.assertIn("architecture_graph", res["mermaid_diagrams"])

    def test_3_ai_saas_simulation(self):
        """
        Test 3: AI SaaS Platform Simulation.
        Verifies AI agent council evaluation, high LLM load modeling, and hybrid routing optimization.
        """
        res = self.adapter.simulate_and_certify(
            idea_prompt="Build an autonomous AI Content Generation SaaS with LLM API integrations.",
            project_name="AISaasPlatform",
            security_level="HIGH",
            architecture_type="EVENT_DRIVEN",
            target_concurrent_users=25000
        )
        
        council = res["council_simulation"]
        self.assertEqual(council["consensus_status"], "APPROVED")
        self.assertGreaterEqual(council["overall_confidence_score"], 0.70)
        self.assertGreater(len(res["optimizations"]), 0)
        self.assertTrue(any(opt["category"] == "AI_MODEL" for opt in res["optimizations"]))

    def test_4_large_enterprise_erp_simulation(self):
        """
        Test 4: Large Enterprise ERP Simulation.
        Verifies complex governance standards (SOC2/GDPR), deep dependency graphs, and enterprise risk management.
        """
        res = self.adapter.simulate_and_certify(
            idea_prompt="Build a global enterprise ERP system with supply chain tracking and SAP integration.",
            project_name="EnterpriseERP",
            security_level="HIGH",
            compliance_standard="SOC2",
            architecture_type="MICROSERVICES",
            target_concurrent_users=100000
        )
        
        self.assertEqual(res["digital_twin"].compliance_standard, "SOC2")
        self.assertIn("sequence_diagram", res["mermaid_diagrams"])
        self.assertGreaterEqual(res["prediction"].quality_forecast_score, 0.85)

    def test_5_infrastructure_failure_auto_recovery(self):
        """
        Test 5: Infrastructure Failure & Auto Recovery Simulation.
        Verifies fault injection (Database Failure, Redis Failure) and automated self-healing remediation.
        """
        custom_fail = [
            FailureScenario(
                failure_type=FailureType.DATABASE_FAILURE,
                target_component="PostgreSQL Primary",
                trigger_step=10,
                severity="CRITICAL"
            )
        ]
        
        res = self.adapter.simulate_and_certify(
            idea_prompt="Resilience test app for failure injection.",
            project_name="ResilienceApp",
            target_concurrent_users=10000,
            custom_failures=custom_fail
        )
        
        recovery_logs = res["recovery_logs"]
        self.assertGreater(len(recovery_logs), 0)
        db_rec = [r for r in recovery_logs if r["failure_type"] == FailureType.DATABASE_FAILURE.value]
        self.assertEqual(len(db_rec), 1)
        self.assertEqual(db_rec[0]["strategy"], RecoveryStrategy.REPLICA_PROMOTION.value)
        self.assertTrue(db_rec[0]["is_resolved"])

    def test_6_scaling_to_10_million_users(self):
        """
        Test 6: Scaling to 10 Million Users Simulation.
        Verifies extreme load behavior, Kubernetes container scaling (thousands of pods), and throughput limits.
        """
        res = self.adapter.simulate_and_certify(
            idea_prompt="Massive scale global social network.",
            project_name="Scale10MApp",
            security_level="HIGH",
            architecture_type="EVENT_DRIVEN",
            target_concurrent_users=10000000
        )
        
        infra = res["infrastructure_simulation"]
        self.assertGreaterEqual(infra.kubernetes_pods_count, 6000)
        self.assertGreaterEqual(infra.max_supported_concurrent_users, 10000000)
        self.assertGreater(infra.scaling_throughput_rps, 1000000.0)

    def test_7_economic_forecast(self):
        """
        Test 7: Economic Forecast Simulation.
        Verifies MRR/ARR calculation, ROI prediction, break-even timeline, and unprofitable scenario flagging.
        """
        # Profitable scenario
        res_prof = self.adapter.simulate_and_certify(
            idea_prompt="High margin SaaS.",
            project_name="ProfitableSaaS",
            unprofitable_test=False
        )
        econ_prof = res_prof["economic_simulation"]
        self.assertGreater(econ_prof.mrr, 0.0)
        self.assertGreater(econ_prof.profit_margin_pct, 0.0)
        self.assertTrue(res_prof["is_certified"])

        # Unprofitable scenario
        res_unprof = self.adapter.simulate_and_certify(
            idea_prompt="Failing unviable business idea.",
            project_name="UnviableApp",
            unprofitable_test=True
        )
        econ_unprof = res_unprof["economic_simulation"]
        self.assertLess(econ_unprof.cash_flow, 0.0)
        self.assertFalse(res_unprof["is_certified"])

    def test_8_full_factory_simulation_pipeline(self):
        """
        Test 8: Full Factory Simulation Pipeline Integration.
        Verifies Human Idea -> Product Intelligence -> Architecture -> Council -> Delivery -> Business -> Governance -> Digital Twin -> Verification flow.
        """
        twin = self.builder.build_from_idea(
            idea_prompt="Build an autonomous predictive enterprise platform.",
            project_name="FullFactoryApp",
            security_level="HIGH",
            compliance_standard="GDPR"
        )
        
        self.assertIsNotNone(twin.product_spec)
        self.assertIsNotNone(twin.architecture_spec)
        self.assertIsNotNone(twin.delivery_spec)
        self.assertIsNotNone(twin.business_spec)
        self.assertIsNotNone(twin.governance_spec)
        self.assertIsNotNone(twin.council_spec)
        self.assertGreaterEqual(len(twin.snapshots), 1)

        sim_res = self.adapter.simulate_and_certify(
            idea_prompt="Build an autonomous predictive enterprise platform.",
            project_name="FullFactoryApp"
        )
        self.assertIsNotNone(sim_res["simulation_report"])
        self.assertTrue(sim_res["simulation_report"].is_certified)


if __name__ == "__main__":
    unittest.main()
