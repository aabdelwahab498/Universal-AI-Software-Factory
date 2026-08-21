"""
Sprint 7.4 Automated Test Suite — Autonomous Project Manager & Delivery Orchestration Engine
Validates project planning, task decomposition, sprint scheduling, AI estimation, resource allocation,
delivery risk management, release management, and full factory pipeline integration across 5 test scenarios.
"""

import unittest
import sys
from pathlib import Path

# Add project root to sys.path
workspace_dir = Path(__file__).resolve().parent.parent
if str(workspace_dir) not in sys.path:
    sys.path.insert(0, str(workspace_dir))

from mobile_factory.delivery_engine import (
    DeliveryPipelineAdapter,
    AutonomousProjectPlanner,
    TaskDecompositionEngine,
    SprintPlanningEngine,
    AIResourceManager,
    AutonomousReleaseManager
)


class TestDeliveryEngine(unittest.TestCase):
    """
    Automated test suite for Sprint 7.4 Delivery Engine.
    """

    def setUp(self):
        self.adapter = DeliveryPipelineAdapter()
        self.planner = AutonomousProjectPlanner()
        self.decomposer = TaskDecompositionEngine()
        self.sprint_planner = SprintPlanningEngine()
        self.resource_manager = AIResourceManager()
        self.release_manager = AutonomousReleaseManager()

    # ------------------------------------------------------------------
    # TEST 1: Simple CRUD App
    # ------------------------------------------------------------------
    def test_simple_crud_project_plan(self):
        """Validates that project plan is generated for a Simple CRUD App."""
        plan = self.planner.plan_project(
            project_name="SimpleCrudApp",
            vision_desc="Simple task management solution.",
            feature_names=["Task Management"]
        )

        self.assertEqual(plan.project_name, "SimpleCrudApp")
        self.assertGreater(len(plan.epics), 0)
        self.assertGreater(len(plan.milestones), 0)

    # ------------------------------------------------------------------
    # TEST 2: Marketplace System
    # ------------------------------------------------------------------
    def test_marketplace_epics_and_team(self):
        """Validates multiple epics and team assignments for a Marketplace System."""
        plan = self.planner.plan_project(
            project_name="OmniMarketplace",
            vision_desc="Multi-vendor e-commerce platform.",
            feature_names=["Catalog", "Cart", "Checkout"]
        )
        tasks = self.decomposer.decompose_epics(plan.epics, "OmniMarketplace")
        assignments = self.resource_manager.assign_resources(tasks)

        self.assertGreater(len(plan.epics), 1)
        self.assertGreater(len(assignments), 0)
        roles = [a.required_role for a in assignments]
        self.assertTrue(any("BACKEND" in r for r in roles))
        self.assertTrue(any("FRONTEND" in r for r in roles))

    # ------------------------------------------------------------------
    # TEST 3: AI SaaS Platform
    # ------------------------------------------------------------------
    def test_ai_saas_tasks(self):
        """Validates AI tasks, backend tasks, and infrastructure tasks for an AI SaaS Platform."""
        plan = self.planner.plan_project(
            project_name="GenAISaasEngine",
            vision_desc="Generative AI prompt pipeline and autonomous agent router.",
            feature_names=["Prompt Pipeline", "RAG Gateway"]
        )
        tasks = self.decomposer.decompose_epics(plan.epics, "GenAISaasEngine")

        task_types = [t.task_type for t in tasks]
        self.assertIn("AI", task_types)
        self.assertIn("BACKEND", task_types)
        self.assertIn("DEVOPS", task_types)

    # ------------------------------------------------------------------
    # TEST 4: Large Enterprise ERP
    # ------------------------------------------------------------------
    def test_enterprise_erp_multi_sprint(self):
        """Validates multi-sprint roadmap generation for a Large Enterprise ERP."""
        plan = self.planner.plan_project(
            project_name="GlobalERP",
            vision_desc="Enterprise Resource Planning platform.",
            feature_names=["Ledger", "Asset", "Employee"]
        )
        tasks = self.decomposer.decompose_epics(plan.epics, "GlobalERP")
        sprints = self.sprint_planner.plan_sprints(tasks)

        self.assertGreaterEqual(len(sprints), 4)

    # ------------------------------------------------------------------
    # TEST 5: Full Factory Delivery Pipeline
    # ------------------------------------------------------------------
    def test_full_factory_delivery(self):
        """Validates Human Idea -> Product -> Architecture -> Council -> Planning -> Generation -> Verification -> Release (certified = True)."""
        idea = "Build an enterprise financial transaction platform."
        result = self.adapter.execute_full_delivery(
            idea_prompt=idea,
            project_name="FinTechDeliveryApp"
        )

        self.assertEqual(result["project_name"], "FinTechDeliveryApp")
        self.assertEqual(result["status"], "SUCCESS")
        self.assertTrue(result["certified"])
        self.assertIsNotNone(result["project_plan"])
        self.assertIsNotNone(result["release_plan"])
        self.assertIn("PROJECT_DELIVERY_REPORT", result["report_markdown"])


if __name__ == "__main__":
    unittest.main()
