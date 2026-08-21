"""
Sprint 7.2 Automated Test Suite — Multi-Agent Software Engineering Council Engine
Validates multi-agent debate, weighted voting, specialized expert opinions, security vetoes,
council decision making, and full factory pipeline integration across 5 test scenarios.
"""

import unittest
import sys
from pathlib import Path

# Add project root to sys.path
workspace_dir = Path(__file__).resolve().parent.parent
if str(workspace_dir) not in sys.path:
    sys.path.insert(0, str(workspace_dir))

from mobile_factory.software_council import (
    CouncilPipelineAdapter,
    SoftwareCouncilPipeline,
    EngineeringDebateEngine,
    CouncilDecisionEngine,
    AgentRole
)


class TestSoftwareCouncilEngine(unittest.TestCase):
    """
    Automated test suite for Sprint 7.2 Multi-Agent Software Engineering Council Engine.
    """

    def setUp(self):
        self.adapter = CouncilPipelineAdapter()
        self.debate_engine = EngineeringDebateEngine()
        self.decision_engine = CouncilDecisionEngine(self.debate_engine)

    # ------------------------------------------------------------------
    # TEST 1: Simple CRUD Application
    # ------------------------------------------------------------------
    def test_simple_crud_council(self):
        """Validates that council selects Clean Architecture for Simple CRUD apps."""
        proposal = {
            "system_name": "SimpleCrudApp",
            "domain_type": "CRUD",
            "description": "Simple task management and notes application.",
            "security_level": "MEDIUM"
        }
        decision = self.debate_engine.run_debate(proposal, topic="Simple CRUD Architecture Review")

        self.assertEqual(decision.approval_status, "APPROVED")
        self.assertIn("Clean Architecture", decision.selected_solution)
        self.assertGreater(len(decision.opinions), 0)

    # ------------------------------------------------------------------
    # TEST 2: Enterprise ERP System
    # ------------------------------------------------------------------
    def test_enterprise_erp_council(self):
        """Validates that agents recommend DDD + CQRS for Enterprise ERP systems."""
        proposal = {
            "system_name": "GlobalEnterpriseERP",
            "domain_type": "ERP",
            "description": "Enterprise resource planning system with complex domain rules.",
            "target_scale": "ENTERPRISE"
        }
        decision = self.debate_engine.run_debate(proposal, topic="Enterprise ERP Architecture Review")

        self.assertEqual(decision.approval_status, "APPROVED")
        self.assertTrue("DDD" in decision.selected_solution and "CQRS" in decision.selected_solution)

    # ------------------------------------------------------------------
    # TEST 3: AI SaaS Platform
    # ------------------------------------------------------------------
    def test_ai_saas_council(self):
        """Validates that AI Engineer + Architect produce RAG / AI workflow architecture."""
        proposal = {
            "system_name": "GenAISaaSPlatform",
            "domain_type": "AI_SAAS",
            "description": "Generative AI prompt pipeline and autonomous agent router."
        }
        decision = self.debate_engine.run_debate(proposal, topic="AI SaaS Architecture Review")

        self.assertEqual(decision.approval_status, "APPROVED")
        ai_opinion = next(op for op in decision.opinions if op.role == AgentRole.AI_ENGINEER)
        self.assertIn("RAG", ai_opinion.proposed_solution)

    # ------------------------------------------------------------------
    # TEST 4: Security Sensitive Application (Unsafe Architecture)
    # ------------------------------------------------------------------
    def test_security_sensitive_council_block(self):
        """Validates that Security Agent blocks unsafe architecture / hardcoded credentials."""
        proposal = {
            "system_name": "UnsafeBankApp",
            "domain_type": "ENTERPRISE",
            "description": "Financial system with hardcoded password in plain-text.",
            "is_unsafe": True
        }
        decision = self.debate_engine.run_debate(proposal, topic="Unsafe App Review")

        self.assertEqual(decision.approval_status, "BLOCKED")
        self.assertEqual(decision.selected_solution, "BLOCKED_BY_SECURITY")

        # Test through pipeline adapter
        result = self.adapter.process_requirements(
            system_name="UnsafeBankApp",
            domain_type="ENTERPRISE",
            description="Financial system with hardcoded password in plain-text.",
            security_level="UNSAFE"
        )
        self.assertEqual(result["status"], "BLOCKED")
        self.assertFalse(result["certified"])

    # ------------------------------------------------------------------
    # TEST 5: Full Factory Integration
    # ------------------------------------------------------------------
    def test_full_factory_council_integration(self):
        """Validates Requirements -> Architecture -> Council -> Code Gen -> Verification (certified = True)."""
        result = self.adapter.process_requirements(
            system_name="CouncilFinTech",
            domain_type="ENTERPRISE",
            description="Global multi-region financial platform."
        )

        self.assertEqual(result["status"], "SUCCESS")
        self.assertTrue(result["certified"])
        self.assertIsNotNone(result["council_report"])
        self.assertIsNotNone(result["review_report"])
        self.assertIsNotNone(result["verification_report"])
        self.assertIn("SOFTWARE_COUNCIL_REPORT", result["markdown_report"])


if __name__ == "__main__":
    unittest.main()
