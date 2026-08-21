"""
Unit Tests for Autonomous Knowledge Graph & Learning Engine (v1.0.0)
Validates ontology definitions, entity extraction, graph traversal, semantic vector search,
specialized memory subsystems, recommendations, continuous learning, and end-to-end pipeline execution.
"""

import unittest
from mobile_factory.knowledge_engine.models import (
    NodeType, RelationType, KnowledgeNode, KnowledgeEdge, LearningFeedback
)
from mobile_factory.knowledge_engine.ontology_builder import OntologyBuilder
from mobile_factory.knowledge_engine.entity_extractor import EntityExtractor
from mobile_factory.knowledge_engine.relationship_builder import RelationshipBuilder
from mobile_factory.knowledge_engine.knowledge_graph import KnowledgeGraphManager
from mobile_factory.knowledge_engine.project_memory import ProjectMemory
from mobile_factory.knowledge_engine.decision_memory import DecisionMemory
from mobile_factory.knowledge_engine.architecture_memory import ArchitectureMemory
from mobile_factory.knowledge_engine.code_pattern_memory import CodePatternMemory
from mobile_factory.knowledge_engine.bug_memory import BugMemory
from mobile_factory.knowledge_engine.test_memory import TestMemory
from mobile_factory.knowledge_engine.governance_memory import GovernanceMemory
from mobile_factory.knowledge_engine.business_memory import BusinessMemory
from mobile_factory.knowledge_engine.embedding_engine import EmbeddingEngine
from mobile_factory.knowledge_engine.semantic_search import SemanticSearch
from mobile_factory.knowledge_engine.recommendation_engine import RecommendationEngine
from mobile_factory.knowledge_engine.learning_engine import LearningEngine
from mobile_factory.knowledge_engine.feedback_engine import FeedbackEngine
from mobile_factory.knowledge_engine.knowledge_pipeline import KnowledgePipeline
from mobile_factory.knowledge_engine.pipeline_adapter import KnowledgePipelineAdapter


class TestKnowledgeEngine(unittest.TestCase):
    """
    Test suite for Knowledge Graph and Continuous Learning Engine.
    """

    def setUp(self):
        self.adapter = KnowledgePipelineAdapter()
        self.pipeline = self.adapter.pipeline

    def test_1_simple_crud_knowledge_ingestion(self):
        """
        Test 1: Simple CRUD App Knowledge Ingestion & Graph Update.
        """
        res = self.adapter.process_and_certify_knowledge(
            idea_prompt="Build a simple Todo CRUD task management application.",
            project_name="SimpleTodoApp",
            domain="Productivity"
        )
        
        self.assertIsNotNone(res["project_knowledge"])
        self.assertEqual(res["project_knowledge"].project_name, "SimpleTodoApp")
        self.assertGreater(res["graph_summary"]["total_nodes"], 0)
        self.assertIn("AUTONOMOUS KNOWLEDGE GRAPH & LEARNING ENGINE REPORT", res["markdown_report"])

    def test_2_marketplace_graph_traversal(self):
        """
        Test 2: Marketplace Platform Graph Ingestion & Traversal.
        """
        res = self.adapter.process_and_certify_knowledge(
            idea_prompt="Build an online multi-vendor e-commerce marketplace platform.",
            project_name="GlobalMarketplace",
            domain="E-Commerce",
            target_concurrent_users=50000
        )
        
        graph_mgr = self.pipeline.graph_manager
        nodes = list(graph_mgr.graph.nodes.keys())
        self.assertGreaterEqual(len(nodes), 5)

        # Test Shortest Path Traversal
        path = graph_mgr.find_shortest_path(nodes[0], nodes[-1])
        self.assertIsInstance(path, list)

    def test_3_enterprise_erp_graph(self):
        """
        Test 3: Enterprise ERP Complex Graph & Impact Analysis.
        """
        res = self.adapter.process_and_certify_knowledge(
            idea_prompt="Global Enterprise ERP with SAP integration and supply chain tracking.",
            project_name="GlobalERP",
            domain="Enterprise",
            compliance_standard="SOC2",
            target_concurrent_users=100000
        )
        
        graph_mgr = self.pipeline.graph_manager
        root_node_id = list(graph_mgr.graph.nodes.keys())[0]
        
        impact = graph_mgr.get_impact_nodes(root_node_id, max_depth=2)
        deps = graph_mgr.get_dependency_subgraph(root_node_id)
        
        self.assertIsInstance(impact, list)
        self.assertEqual(deps["root_node_id"], root_node_id)

    def test_4_hospital_management_system(self):
        """
        Test 4: Hospital Management System Knowledge Ingestion.
        """
        res = self.adapter.process_and_certify_knowledge(
            idea_prompt="Build a HIPAA compliant hospital patient management platform.",
            project_name="CareHospitalApp",
            domain="Healthcare",
            compliance_standard="HIPAA"
        )
        
        self.assertEqual(res["project_knowledge"].domain, "Healthcare")
        self.assertGreater(len(res["recommendations"]), 0)

    def test_5_ai_saas_platform_memory(self):
        """
        Test 5: AI SaaS Platform Memory & Recommendation.
        """
        res = self.adapter.process_and_certify_knowledge(
            idea_prompt="Build an autonomous AI content generation SaaS.",
            project_name="AISaasGen",
            domain="AI/ML",
            target_concurrent_users=25000
        )
        
        rec_categories = [r.category for r in res["recommendations"]]
        self.assertIn("ARCHITECTURE", rec_categories)
        self.assertIn("SECURITY", rec_categories)

    def test_6_semantic_similarity_search(self):
        """
        Test 6: Semantic Vector Similarity Search.
        """
        # Ingest nodes into graph first
        self.adapter.process_and_certify_knowledge(
            idea_prompt="Microservices REST API with PostgreSQL database and Redis caching.",
            project_name="MicroserviceApp"
        )
        sr = self.pipeline.semantic_search.search_similar_nodes("Microservices REST API database caching")
        self.assertIsNotNone(sr)
        self.assertGreaterEqual(len(sr.matched_nodes), 1)

    def test_7_bug_recommendation(self):
        """
        Test 7: Bug Recommendation & Root Cause Repair.
        """
        bug_mem = self.pipeline.bug_memory
        bugs = bug_mem.find_repairs_for_bug_type("Connection Leak")
        self.assertGreaterEqual(len(bugs), 1)
        self.assertEqual(bugs[0].bug_type, "Database Connection Leak")

    def test_8_architecture_recommendation_engine(self):
        """
        Test 8: Architecture Recommendation Engine.
        """
        rec_engine = self.pipeline.recommendation_engine
        recs = rec_engine.generate_recommendations("High concurrency platform", target_concurrent_users=200000)
        arch_rec = [r for r in recs if r.category == "ARCHITECTURE"][0]
        self.assertIn("Event Driven", arch_rec.recommended_option)

    def test_9_full_knowledge_pipeline(self):
        """
        Test 9: Full End-to-End Knowledge Pipeline.
        """
        res = self.pipeline.process_and_learn(
            idea_prompt="Full pipeline end-to-end knowledge learning test.",
            project_name="FullPipelineApp"
        )
        
        self.assertIsNotNone(res["markdown_report"])
        self.assertIn("KNOWLEDGE GRAPH", res["markdown_report"])

    def test_10_continuous_learning_and_feedback(self):
        """
        Test 10: Continuous Learning & Feedback Loop.
        """
        feedback_engine = self.pipeline.feedback_engine
        learning_engine = self.pipeline.learning_engine
        
        initial_iterations = learning_engine.learning_iterations
        
        feedback_engine.submit_feedback(
            source_component="VerificationEngine",
            target_node_id="node_service_01",
            score=1.0,
            comment="100% test coverage achieved."
        )
        
        self.assertEqual(learning_engine.learning_iterations, initial_iterations + 1)


if __name__ == "__main__":
    unittest.main()
