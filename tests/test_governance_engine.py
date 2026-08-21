"""
Sprint 7.5 Automated Test Suite — Autonomous Enterprise Governance & Compliance Intelligence Engine
Validates governance policy evaluation, regulatory compliance (GDPR, HIPAA, SOC2, ISO27001),
architecture governance, OWASP security posture, engineering standards, audit logging,
risk management, and full enterprise factory pipeline integration across 5 test scenarios.
"""

import unittest
import sys
from pathlib import Path

# Add project root to sys.path
workspace_dir = Path(__file__).resolve().parent.parent
if str(workspace_dir) not in sys.path:
    sys.path.insert(0, str(workspace_dir))

from mobile_factory.governance_engine import (
    GovernancePipelineAdapter,
    AutonomousComplianceEngine,
    SecurityGovernanceEngine,
    ArchitectureGovernanceEngine
)


class TestGovernanceEngine(unittest.TestCase):
    """
    Automated test suite for Sprint 7.5 Governance Engine.
    """

    def setUp(self):
        self.adapter = GovernancePipelineAdapter()
        self.compliance_engine = AutonomousComplianceEngine()
        self.security_governance = SecurityGovernanceEngine()
        self.arch_governance = ArchitectureGovernanceEngine()

    # ------------------------------------------------------------------
    # TEST 1: Simple CRUD Application Governance Validation
    # ------------------------------------------------------------------
    def test_simple_crud_governance(self):
        """Validates governance validation for a Simple CRUD Application (status = PASS)."""
        result = self.adapter.audit_and_certify(
            idea_prompt="Build a simple task management app",
            project_name="SimpleCrudApp",
            security_level="HIGH"
        )

        self.assertEqual(result["status"], "PASS")
        self.assertTrue(result["certified"])
        self.assertEqual(result["governance_report"].compliance_score, 100.0)

    # ------------------------------------------------------------------
    # TEST 2: Marketplace Platform (RBAC, Payments, Data Protection)
    # ------------------------------------------------------------------
    def test_marketplace_governance(self):
        """Validates RBAC, payments security, and data protection for a Marketplace platform (PASS)."""
        result = self.adapter.audit_and_certify(
            idea_prompt="Build a multi-vendor e-commerce marketplace platform with payment gateway",
            project_name="OmniMarketplace",
            compliance_standard="GDPR"
        )

        self.assertEqual(result["status"], "PASS")
        self.assertTrue(result["certified"])
        self.assertEqual(result["governance_report"].security_score, 100.0)

    # ------------------------------------------------------------------
    # TEST 3: Healthcare System (HIPAA, Audit Logging, Encryption)
    # ------------------------------------------------------------------
    def test_healthcare_system_hipaa_governance(self):
        """Validates HIPAA controls, audit logging, and encryption for a Healthcare system (PASS)."""
        result = self.adapter.audit_and_certify(
            idea_prompt="Build a hospital patient EMR system with doctor appointments and medical records",
            project_name="HealthCareEMR",
            compliance_standard="HIPAA"
        )

        self.assertEqual(result["status"], "PASS")
        self.assertTrue(result["certified"])
        self.assertEqual(result["compliance_report"].standard_name, "HIPAA")

    # ------------------------------------------------------------------
    # TEST 4: Insecure Application (Plain Passwords & Exposed Secrets)
    # ------------------------------------------------------------------
    def test_insecure_application_blocked(self):
        """Validates that insecure app with plain passwords and missing authorization is BLOCKED."""
        result = self.adapter.audit_and_certify(
            idea_prompt="Build a bank system with plain password and missing authorization and exposed secret",
            project_name="InsecureBankApp",
            security_level="UNSAFE"
        )

        self.assertEqual(result["status"], "BLOCKED")
        self.assertFalse(result["certified"])
        self.assertGreater(len(result["governance_report"].violations), 0)
        self.assertEqual(result["governance_report"].security_score, 0.0)

    # ------------------------------------------------------------------
    # TEST 5: Enterprise Full Pipeline Integration
    # ------------------------------------------------------------------
    def test_enterprise_full_pipeline_governance(self):
        """Validates Human Idea -> Product -> Arch -> Council -> Code Gen -> Verification -> Governance (certified = True)."""
        result = self.adapter.audit_and_certify(
            idea_prompt="Build an enterprise Quran education platform with AI tutors",
            project_name="EnterpriseQuranPlatform",
            security_level="HIGH"
        )

        self.assertEqual(result["project_name"], "EnterpriseQuranPlatform")
        self.assertEqual(result["status"], "PASS")
        self.assertTrue(result["certified"])
        self.assertIsNotNone(result["governance_report"])
        self.assertIn("ENTERPRISE_GOVERNANCE_REPORT", result["report_markdown"])


if __name__ == "__main__":
    unittest.main()
