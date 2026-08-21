"""
Sprint 7.3 Automated Test Suite — Autonomous Product Intelligence & Requirements Engineering Engine
Validates natural language requirement extraction, product discovery, persona generation, user journey mapping,
MoSCoW feature prioritization, user story generation, strategy formulation, and full factory pipeline integration across 5 test scenarios.
"""

import unittest
import sys
from pathlib import Path

# Add project root to sys.path
workspace_dir = Path(__file__).resolve().parent.parent
if str(workspace_dir) not in sys.path:
    sys.path.insert(0, str(workspace_dir))

from mobile_factory.product_intelligence import (
    ProductPipelineAdapter,
    RequirementAnalyzer,
    ProductDiscoveryEngine,
    PersonaGenerationEngine,
    FeaturePrioritizationEngine,
    UserStoryGenerator
)


class TestProductIntelligenceEngine(unittest.TestCase):
    """
    Automated test suite for Sprint 7.3 Product Intelligence Engine.
    """

    def setUp(self):
        self.adapter = ProductPipelineAdapter()
        self.req_analyzer = RequirementAnalyzer()
        self.discovery_engine = ProductDiscoveryEngine()
        self.persona_engine = PersonaGenerationEngine()
        self.feature_engine = FeaturePrioritizationEngine()
        self.user_story_generator = UserStoryGenerator()

    # ------------------------------------------------------------------
    # TEST 1: Simple Todo Application
    # ------------------------------------------------------------------
    def test_simple_todo_application(self):
        """Validates feature & user story generation for a simple Todo Application."""
        idea = "Create a simple multi-platform Todo task management app with category tags."
        reqs = self.req_analyzer.analyze_idea(idea)
        features = self.feature_engine.generate_features(idea, reqs["functional_requirements"])
        personas = self.persona_engine.generate_personas(idea, reqs["actors"])
        stories = self.user_story_generator.generate_user_stories(features, personas)

        self.assertGreater(len(features), 0)
        self.assertGreater(len(stories), 0)
        self.assertTrue(any(f.priority == "MUST_HAVE" for f in features))

    # ------------------------------------------------------------------
    # TEST 2: Marketplace Platform
    # ------------------------------------------------------------------
    def test_marketplace_personas(self):
        """Validates Buyer, Seller, and Admin persona generation for a Marketplace Platform."""
        idea = "Build a multi-vendor e-commerce marketplace platform for independent sellers."
        reqs = self.req_analyzer.analyze_idea(idea)
        personas = self.persona_engine.generate_personas(idea, reqs["actors"])

        roles = [p.role for p in personas]
        self.assertTrue(any("Buyer" in r for r in roles))
        self.assertTrue(any("Seller" in r for r in roles))
        self.assertTrue(any("Admin" in r for r in roles))

    # ------------------------------------------------------------------
    # TEST 3: Quran Education Platform
    # ------------------------------------------------------------------
    def test_quran_education_personas(self):
        """Validates Child, Parent, Teacher, and Admin personas for a Quran Education Platform."""
        idea = "Create a Quran learning and memorization platform for children."
        reqs = self.req_analyzer.analyze_idea(idea)
        personas = self.persona_engine.generate_personas(idea, reqs["actors"])

        roles = [p.role for p in personas]
        self.assertTrue(any("Child" in r or "Learner" in r for r in roles))
        self.assertTrue(any("Parent" in r for r in roles))
        self.assertTrue(any("Teacher" in r for r in roles))

    # ------------------------------------------------------------------
    # TEST 4: AI SaaS Product
    # ------------------------------------------------------------------
    def test_ai_saas_requirements(self):
        """Validates AI requirement extraction for an AI SaaS Product."""
        idea = "Build an autonomous AI SaaS platform with LLM prompt execution and RAG retrieval."
        reqs = self.req_analyzer.analyze_idea(idea)

        self.assertGreater(len(reqs["ai_requirements"]), 0)
        self.assertTrue(any("LLM" in r or "RAG" in r for r in reqs["ai_requirements"]))

    # ------------------------------------------------------------------
    # TEST 5: Full Factory Pipeline Integration
    # ------------------------------------------------------------------
    def test_full_factory_product_pipeline(self):
        """Validates Human Idea -> Product Intelligence -> Architecture -> Council -> Code Gen -> Verification (certified = True)."""
        idea = "Build an enterprise Quran education platform with AI tutors."
        result = self.adapter.process_idea(
            idea_prompt=idea,
            project_name="QuranAcademyApp"
        )

        self.assertEqual(result["project_name"], "QuranAcademyApp")
        self.assertEqual(result["status"], "SUCCESS")
        self.assertTrue(result["certified"])
        self.assertIsNotNone(result["product_analysis"])
        self.assertIn("PRODUCT_INTELLIGENCE_REPORT", result["prd_markdown"])


if __name__ == "__main__":
    unittest.main()
