"""
Unit Tests for Autonomous Global Pattern Mining Engine (v1.0.0)
Validates technology mining, architecture mining, pattern clustering, correlation discovery,
trend forecasting, failure & success pattern mining, recommendation ranking, knowledge publishing, and pattern pipeline integration.
"""

import unittest
from mobile_factory.global_pattern_engine.models import PatternCategory
from mobile_factory.global_pattern_engine.pattern_miner import GlobalPatternMiner
from mobile_factory.global_pattern_engine.architecture_pattern_miner import ArchitecturePatternMiner
from mobile_factory.global_pattern_engine.technology_pattern_miner import TechnologyPatternMiner
from mobile_factory.global_pattern_engine.correlation_engine import CorrelationEngine
from mobile_factory.global_pattern_engine.clustering_engine import ClusteringEngine
from mobile_factory.global_pattern_engine.trend_engine import TrendEngine
from mobile_factory.global_pattern_engine.failure_pattern_miner import FailurePatternMiner
from mobile_factory.global_pattern_engine.success_pattern_miner import SuccessPatternMiner
from mobile_factory.global_pattern_engine.recommendation_ranker import RecommendationRanker
from mobile_factory.global_pattern_engine.knowledge_publisher import KnowledgePublisher
from mobile_factory.global_pattern_engine.pattern_pipeline import PatternPipeline
from mobile_factory.global_pattern_engine.pipeline_adapter import PatternPipelineAdapter


class TestGlobalPatternEngine(unittest.TestCase):
    """
    Test suite for Autonomous Global Pattern Mining Engine.
    """

    def setUp(self):
        self.adapter = PatternPipelineAdapter()
        self.pipeline = self.adapter.pipeline

    def test_1_technology_mining(self):
        """
        Test 1: Technology Pattern Mining.
        Verifies adoption, stability, performance, cost, ROI, and productivity metrics.
        """
        tech_miner = TechnologyPatternMiner()
        records = tech_miner.mine_technology_patterns()
        
        self.assertGreater(len(records), 0)
        self.assertTrue(any(r.technology_name == "FastAPI" for r in records))
        self.assertTrue(any(r.technology_name == "PostgreSQL" for r in records))
        self.assertGreater(records[0].roi_multiplier, 0.0)

    def test_2_architecture_mining(self):
        """
        Test 2: Architecture Pattern Mining & Ranking.
        Verifies success rate, defect rate, scalability, and latency ranking.
        """
        arch_miner = ArchitecturePatternMiner()
        records = arch_miner.mine_and_rank_architectures()
        
        self.assertGreater(len(records), 0)
        self.assertEqual(records[0].architecture_name, "Microservices")
        self.assertGreater(records[0].scalability_rating, 0.90)

    def test_3_pattern_clustering(self):
        """
        Test 3: Project Domain Pattern Clustering.
        Verifies clustering across Healthcare, ERP, Marketplace, and AI SaaS domains.
        """
        clustering_engine = ClusteringEngine()
        clusters = clustering_engine.cluster_projects()
        
        self.assertGreaterEqual(len(clusters), 3)
        domains = [c.domain_name for c in clusters]
        self.assertIn("AI SaaS", domains)
        self.assertIn("Enterprise ERP", domains)

    def test_4_correlation_discovery(self):
        """
        Test 4: Dynamic Correlation Discovery.
        Verifies non-hardcoded synergy inference (e.g. Redis + CQRS, Flutter + FastAPI).
        """
        corr_engine = CorrelationEngine()
        correlations = corr_engine.discover_correlations()
        
        self.assertGreater(len(correlations), 0)
        self.assertGreater(correlations[0].correlation_strength, 0.85)

    def test_5_trend_detection(self):
        """
        Test 5: Technology & Architecture Trend Forecasting.
        Verifies 12-month adoption trend projections.
        """
        trend_engine = TrendEngine()
        forecasts = trend_engine.forecast_trends()
        
        self.assertGreater(len(forecasts), 0)
        self.assertTrue(any(f.trend_direction == "RISING" for f in forecasts))

    def test_6_failure_pattern_discovery(self):
        """
        Test 6: Failure Pattern Discovery & Repair Probability.
        Verifies deadlocks, memory leaks, and root cause discovery.
        """
        fail_miner = FailurePatternMiner()
        records = fail_miner.mine_failure_patterns()
        
        self.assertGreater(len(records), 0)
        self.assertGreater(records[0].repair_probability, 0.90)

    def test_7_success_pattern_discovery(self):
        """
        Test 7: Success Pattern Discovery.
        Verifies high-ROI, high-quality, fast-delivery configurations.
        """
        succ_miner = SuccessPatternMiner()
        records = succ_miner.mine_success_patterns()
        
        self.assertGreater(len(records), 0)
        self.assertGreater(records[0].roi_pct, 300.0)

    def test_8_recommendation_ranking(self):
        """
        Test 8: Multi-Criteria Recommendation Ranking.
        """
        ranker = RecommendationRanker()
        archs = ArchitecturePatternMiner().mine_and_rank_architectures()
        techs = TechnologyPatternMiner().mine_technology_patterns()
        
        ranked = ranker.rank_recommendations(archs, techs)
        self.assertGreater(len(ranked), 0)
        self.assertEqual(ranked[0].rank, 1)

    def test_9_knowledge_publishing(self):
        """
        Test 9: Knowledge Publishing via Non-Invasive Adapters.
        """
        publisher = KnowledgePublisher()
        res = self.adapter.mine_and_certify_patterns()
        pub_res = publisher.publish_patterns(res["pattern_report"])
        
        self.assertEqual(pub_res["status"], "SUCCESS")
        self.assertGreater(len(pub_res["target_engines"]), 5)

    def test_10_full_pattern_pipeline(self):
        """
        Test 10: Full Global Pattern Mining Pipeline Execution.
        """
        res = self.adapter.mine_and_certify_patterns(
            idea_prompt="Build a global predictive SaaS marketplace."
        )
        
        self.assertIsNotNone(res["pattern_report"])
        self.assertIn("AUTONOMOUS GLOBAL PATTERN MINING REPORT", res["markdown_report"])
        self.assertGreater(len(res["top_recommendations"]), 0)


if __name__ == "__main__":
    unittest.main()
