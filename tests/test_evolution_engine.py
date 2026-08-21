"""
Unit Tests for Self-Evolving Engineering Intelligence Engine (v1.0.0)
Validates strategy analysis, domain evolutions, prompt A/B testing, simulation validation,
confidence scoring, rollback safety, continuous optimization, and executive reporting.
"""

import unittest
from mobile_factory.evolution_engine.models import (
    EvolutionStrategy, ImprovementOpportunity, EvolutionStatus
)
from mobile_factory.evolution_engine.performance_collector import PerformanceCollector
from mobile_factory.evolution_engine.metrics_engine import MetricsEngine
from mobile_factory.evolution_engine.strategy_analyzer import StrategyAnalyzer
from mobile_factory.evolution_engine.improvement_detector import ImprovementDetector
from mobile_factory.evolution_engine.architecture_evolution import ArchitectureEvolution
from mobile_factory.evolution_engine.code_generation_evolution import CodeGenerationEvolution
from mobile_factory.evolution_engine.verification_evolution import VerificationEvolution
from mobile_factory.evolution_engine.governance_evolution import GovernanceEvolution
from mobile_factory.evolution_engine.business_evolution import BusinessEvolution
from mobile_factory.evolution_engine.digital_twin_evolution import DigitalTwinEvolution
from mobile_factory.evolution_engine.knowledge_evolution import KnowledgeEvolution
from mobile_factory.evolution_engine.agent_evolution import AgentEvolution
from mobile_factory.evolution_engine.prompt_evolution import PromptEvolution
from mobile_factory.evolution_engine.policy_evolution import PolicyEvolution
from mobile_factory.evolution_engine.workflow_evolution import WorkflowEvolution
from mobile_factory.evolution_engine.decision_evolution import DecisionEvolution
from mobile_factory.evolution_engine.benchmark_engine import BenchmarkEngine
from mobile_factory.evolution_engine.ab_testing_engine import ABTestingEngine
from mobile_factory.evolution_engine.simulation_validator import SimulationValidator
from mobile_factory.evolution_engine.confidence_engine import ConfidenceEngine
from mobile_factory.evolution_engine.rollback_engine import RollbackEngine
from mobile_factory.evolution_engine.continuous_optimizer import ContinuousOptimizer
from mobile_factory.evolution_engine.evolution_pipeline import EvolutionPipeline
from mobile_factory.evolution_engine.pipeline_adapter import EvolutionPipelineAdapter
from mobile_factory.evolution_engine.agent_performance import AgentPerformanceTracker


class TestEvolutionEngine(unittest.TestCase):
    """
    Test suite for Self-Evolving Engineering Intelligence engine.
    """

    def setUp(self):
        self.adapter = EvolutionPipelineAdapter()
        self.pipeline = self.adapter.pipeline

    def test_1_strategy_learning(self):
        """
        Test 1: Strategy Learning Analysis.
        Verifies historical decision win rate calculation and tech stack analysis.
        """
        collector = PerformanceCollector()
        snapshot = collector.collect_telemetry()
        
        analyzer = StrategyAnalyzer()
        analyses = analyzer.analyze_strategies(snapshot)
        
        self.assertGreater(len(analyses), 0)
        self.assertGreater(analyses[0].win_rate, 0.90)
        self.assertIn("FastAPI", analyses[0].top_performing_technologies)

    def test_2_architecture_evolution(self):
        """
        Test 2: Architecture Evolution.
        Verifies architectural strategy modification and DB pooler proxy optimization.
        """
        arch_evo = ArchitectureEvolution()
        opp = ImprovementOpportunity("opp_arch_1", "ARCHITECTURE", "DB Bottleneck", "High DB contention", 0.15, 0.02)
        strat = arch_evo.evolve_architecture(opp)
        
        self.assertEqual(strat.category, "ARCHITECTURE")
        self.assertTrue(strat.is_active)
        self.assertIn("PgBouncer", strat.proposed_change)

    def test_3_prompt_optimization(self):
        """
        Test 3: Prompt Optimization & Variant Candidate Generation.
        """
        prompt_evo = PromptEvolution()
        exp = prompt_evo.create_prompt_experiment("CodeGen", "Generate microservice code")
        res = prompt_evo.evaluate_experiment(exp)
        
        self.assertTrue(exp.is_completed)
        self.assertIsNotNone(exp.winning_variant_id)
        self.assertGreater(res.improvement_pct, 0.0)

    def test_4_workflow_optimization(self):
        """
        Test 4: Workflow Optimization.
        Verifies pipeline execution graph parallelization strategy.
        """
        wf_evo = WorkflowEvolution()
        opp = ImprovementOpportunity("opp_wf_1", "WORKFLOW", "Pipeline Latency", "Sequential execution", 45.0, 27.0)
        strat = wf_evo.evolve_workflow(opp)
        
        self.assertEqual(strat.category, "WORKFLOW")
        self.assertIn("parallel", strat.proposed_change.lower())

    def test_5_verification_evolution(self):
        """
        Test 5: Verification Evolution.
        Verifies test generation and AST-based patch repair evolution.
        """
        verif_evo = VerificationEvolution()
        opp = ImprovementOpportunity("opp_verif_1", "VERIFICATION", "Repair Speed", "Slow patch validation", 0.92, 0.98)
        strat = verif_evo.evolve_verification(opp)
        
        self.assertEqual(strat.category, "VERIFICATION")
        self.assertIn("AST-based", strat.proposed_change)

    def test_6_governance_evolution(self):
        """
        Test 6: Governance Policy Evolution.
        Verifies zero-trust IAM and security rule evolution.
        """
        gov_evo = GovernanceEvolution()
        opp = ImprovementOpportunity("opp_gov_1", "GOVERNANCE", "Compliance", "Manual audit check", 0.90, 1.0)
        strat = gov_evo.evolve_governance(opp)
        
        self.assertEqual(strat.category, "GOVERNANCE")
        self.assertIn("SOC2", strat.rationale)

    def test_7_business_evolution(self):
        """
        Test 7: Business Evolution.
        Verifies AI token expenditure optimization and hybrid model routing.
        """
        biz_evo = BusinessEvolution()
        opp = ImprovementOpportunity("opp_biz_1", "BUSINESS", "AI Cost", "High token cost", 1.50, 0.65)
        strat = biz_evo.evolve_business(opp)
        
        self.assertEqual(strat.category, "BUSINESS")
        self.assertIn("Hybrid Model", strat.proposed_change)

    def test_8_ab_testing_engine(self):
        """
        Test 8: A/B Testing Engine Execution.
        """
        ab_engine = ABTestingEngine()
        result = ab_engine.run_experiment("SoftwareCouncil", "Analyze project proposal")
        
        self.assertIsNotNone(result.winner_variant_name)
        self.assertGreater(result.confidence_level, 0.90)

    def test_9_rollback_validation(self):
        """
        Test 9: Rollback Engine Validation.
        Verifies automated rollback execution upon simulated low confidence/regression.
        """
        rb_engine = RollbackEngine()
        strat = EvolutionStrategy("strat_test", "TEST", "TestComponent", "Risky change", "Test rationale")
        strat.is_active = True
        
        record = rb_engine.execute_rollback(strat, "Low Confidence Rating")
        
        self.assertFalse(strat.is_active)
        self.assertEqual(record.status, "SUCCESS")
        self.assertEqual(len(rb_engine.rollback_history), 1)

    def test_10_full_continuous_evolution_pipeline(self):
        """
        Test 10: Full Continuous Evolution Pipeline Execution.
        """
        res = self.adapter.execute_self_evolution()
        
        self.assertIsNotNone(res["evolution_report"])
        self.assertEqual(res["evolution_report"].status, EvolutionStatus.DEPLOYED)
        self.assertIn("SELF-EVOLVING ENGINEERING INTELLIGENCE REPORT", res["markdown_report"])
        self.assertGreater(len(res["deployed_strategies"]), 0)

    def test_11_agent_performance_tracker(self):
        """
        Test 11: Agent Performance Tracker Execution.
        Verifies Software Council agent performance scoring and recommendations.
        """
        tracker = AgentPerformanceTracker()
        records = tracker.track_agent_performance([])
        self.assertGreater(len(records), 0)
        self.assertEqual(records[0].agent_role, "SOFTWARE_ARCHITECT")
        self.assertGreater(records[0].accuracy_score, 90.0)


if __name__ == "__main__":
    unittest.main()
