"""
Sprint 7.1 Automated Test Suite — Autonomous AI Software Architect Engine
Validates requirements analysis, DDD domain discovery, architecture selection, tech stack selection,
database design, API contracts, security models, observability, deployment blueprints, ADRs,
roadmaps, and quality validation across 9 domain scenarios.
"""

import unittest
import sys
from pathlib import Path

# Add project root to sys.path
workspace_dir = Path(__file__).resolve().parent.parent
if str(workspace_dir) not in sys.path:
    sys.path.insert(0, str(workspace_dir))

from mobile_factory.architecture_engine import (
    ArchitecturePipelineAdapter,
    RequirementSpec,
    MasterArchitectureReport,
)
from mobile_factory.code_generation import CodeGenerationPipelineAdapter
from mobile_factory.verification_engine import VerificationPipelineAdapter


class TestArchitectureEngine(unittest.TestCase):
    """
    Automated test suite for Sprint 7.1 AI Software Architect Engine.
    """

    def setUp(self):
        self.adapter = ArchitecturePipelineAdapter()
        self.code_gen_adapter = CodeGenerationPipelineAdapter()
        self.verification_adapter = VerificationPipelineAdapter()

    # ------------------------------------------------------------------
    # TEST 1: Simple CRUD
    # ------------------------------------------------------------------
    def test_simple_crud_architecture(self):
        """Validates architecture blueprint for Simple CRUD application."""
        spec = RequirementSpec(
            system_name="SimpleTasks",
            domain_type="CRUD",
            description="Simple task management and notes application."
        )
        report = self.adapter.design_system_architecture(spec)

        self.assertEqual(report.system_name, "SimpleTasks")
        self.assertTrue(report.validation_result.is_valid)
        self.assertEqual(report.quality_score, 100.0)
        self.assertIn("Clean Architecture", report.architecture_decision.architecture_style)
        self.assertGreater(len(report.domain_model.entities), 0)

    # ------------------------------------------------------------------
    # TEST 2: Marketplace
    # ------------------------------------------------------------------
    def test_marketplace_architecture(self):
        """Validates architecture blueprint for E-Commerce Marketplace."""
        spec = RequirementSpec(
            system_name="OmniMarket",
            domain_type="MARKETPLACE",
            description="Multi-vendor e-commerce marketplace platform."
        )
        report = self.adapter.design_system_architecture(spec)

        self.assertEqual(report.system_name, "OmniMarket")
        self.assertTrue(report.validation_result.is_valid)
        self.assertIn("Order", [e["name"] for e in report.domain_model.entities])
        self.assertGreater(len(report.api_architecture.endpoints), 0)

    # ------------------------------------------------------------------
    # TEST 3: ERP System
    # ------------------------------------------------------------------
    def test_erp_architecture(self):
        """Validates architecture blueprint for Enterprise Resource Planning (ERP)."""
        spec = RequirementSpec(
            system_name="GlobalERP",
            domain_type="ERP",
            description="Integrated enterprise inventory, finance, and HR platform."
        )
        report = self.adapter.design_system_architecture(spec)

        self.assertEqual(report.system_name, "GlobalERP")
        self.assertTrue(report.validation_result.is_valid)
        self.assertIn("LedgerAccount", [e["name"] for e in report.domain_model.entities])

    # ------------------------------------------------------------------
    # TEST 4: Hospital Management
    # ------------------------------------------------------------------
    def test_hospital_architecture(self):
        """Validates architecture blueprint for Hospital EMR & Healthcare system."""
        spec = RequirementSpec(
            system_name="HealthCareEMR",
            domain_type="HOSPITAL",
            description="Patient record, appointment, and hospital workflow system.",
            compliance_needs=["HIPAA", "GDPR"]
        )
        report = self.adapter.design_system_architecture(spec)

        self.assertEqual(report.system_name, "HealthCareEMR")
        self.assertTrue(report.validation_result.is_valid)
        self.assertIn("Patient", [e["name"] for e in report.domain_model.entities])
        self.assertIn("HIPAA", report.requirement_analysis.compliance)

    # ------------------------------------------------------------------
    # TEST 5: Education Platform
    # ------------------------------------------------------------------
    def test_education_architecture(self):
        """Validates architecture blueprint for Education LMS platform."""
        spec = RequirementSpec(
            system_name="EduLearnLMS",
            domain_type="EDUCATION",
            description="Online course catalog and student assignment platform."
        )
        report = self.adapter.design_system_architecture(spec)

        self.assertEqual(report.system_name, "EduLearnLMS")
        self.assertTrue(report.validation_result.is_valid)

    # ------------------------------------------------------------------
    # TEST 6: AI SaaS Engine
    # ------------------------------------------------------------------
    def test_ai_saas_architecture(self):
        """Validates architecture blueprint for AI SaaS platform."""
        spec = RequirementSpec(
            system_name="GenAISaaS",
            domain_type="AI_SAAS",
            description="Generative AI prompt pipeline and autonomous agent router."
        )
        report = self.adapter.design_system_architecture(spec)

        self.assertEqual(report.system_name, "GenAISaaS")
        self.assertTrue(report.validation_result.is_valid)
        self.assertGreater(len(report.requirement_analysis.ai_requirements), 0)

    # ------------------------------------------------------------------
    # TEST 7: Microservices System
    # ------------------------------------------------------------------
    def test_microservices_architecture(self):
        """Validates architecture blueprint for Distributed Microservices."""
        spec = RequirementSpec(
            system_name="CloudMicroserviceMesh",
            domain_type="MICROSERVICES",
            description="High-throughput distributed microservice mesh."
        )
        report = self.adapter.design_system_architecture(spec)

        self.assertEqual(report.system_name, "CloudMicroserviceMesh")
        self.assertTrue(report.validation_result.is_valid)
        self.assertIn("Microservices", report.architecture_decision.architecture_style)

    # ------------------------------------------------------------------
    # TEST 8: Legacy Migration
    # ------------------------------------------------------------------
    def test_legacy_migration_architecture(self):
        """Validates architecture blueprint for Legacy Monolith Migration."""
        spec = RequirementSpec(
            system_name="LegacyBankMigrator",
            domain_type="MIGRATION",
            description="Mainframe monolith refactoring into cloud-native microservices."
        )
        report = self.adapter.design_system_architecture(spec)

        self.assertEqual(report.system_name, "LegacyBankMigrator")
        self.assertTrue(report.validation_result.is_valid)

    # ------------------------------------------------------------------
    # TEST 9: Enterprise Scale System (Full Factory End-to-End Pipeline)
    # ------------------------------------------------------------------
    def test_enterprise_scale_system_pipeline(self):
        """Validates Architect Engine blueprint feeding into Code Generation & Verification Engine."""
        spec = RequirementSpec(
            system_name="EnterpriseFinTech",
            domain_type="ENTERPRISE",
            description="Global multi-region financial platform with event streaming.",
            target_scale="ENTERPRISE",
            expected_users=1000000
        )
        arch_report = self.adapter.design_system_architecture(spec)

        self.assertEqual(arch_report.system_name, "EnterpriseFinTech")
        self.assertTrue(arch_report.validation_result.is_valid)
        self.assertEqual(arch_report.quality_score, 100.0)

        # Convert to downstream CodeGenerationSpec
        code_spec = self.adapter.to_code_generation_spec(arch_report)
        self.assertEqual(code_spec.application_name, "EnterpriseFinTech")

        # Generate code & verify
        gen_report = self.code_gen_adapter.generate_code_for_spec(code_spec)
        ver_report = self.verification_adapter.verify_code_generation_report(gen_report)

        self.assertEqual(ver_report.status, "SUCCESS")
        self.assertTrue(ver_report.summary.certified)


if __name__ == "__main__":
    unittest.main()
