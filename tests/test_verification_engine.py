"""
Sprint 6.4 Automated Test Suite — Autonomous Verification Engine
Validates autonomous compilation, unit testing, integration testing, static analysis,
automatic repair, and quality gate certification across Flutter, React, ASP.NET Core, and FastAPI.
"""

import unittest
import sys
from pathlib import Path

# Add project root to sys.path
workspace_dir = Path(__file__).resolve().parent.parent
if str(workspace_dir) not in sys.path:
    sys.path.insert(0, str(workspace_dir))

from mobile_factory.code_generation import (
    CodeGenerationPipelineAdapter,
    CodeGenerationSpec,
    DomainEntity,
    DomainEntityField,
    GeneratedProject,
    GeneratedFile,
)
from mobile_factory.verification_engine import (
    VerificationPipelineAdapter,
    VerificationReport,
    AutonomousCompilerEngine,
    AutonomousUnitTestEngine,
    AutonomousIntegrationTestEngine,
    StaticCodeAnalysisEngine,
    AutonomousCodeRepairEngine,
)


class TestVerificationEngine(unittest.TestCase):
    """
    Automated test suite for Sprint 6.4 Verification Engine.
    """

    def setUp(self):
        self.code_gen_adapter = CodeGenerationPipelineAdapter()
        self.verification_adapter = VerificationPipelineAdapter()
        self.sample_entities = [
            DomainEntity(
                entity_name="Order",
                fields=[
                    DomainEntityField(field_name="OrderTotal", field_type="double", is_required=True),
                    DomainEntityField(field_name="CustomerEmail", field_type="string", is_required=True),
                ]
            )
        ]

    # ------------------------------------------------------------------
    # TEST 1: Flutter Verification
    # ------------------------------------------------------------------
    def test_flutter_verification(self):
        """Validates Flutter project verification (flutter analyze, flutter test, compilation)."""
        gen_report = self.code_gen_adapter.generate_single_platform("MobileOrderApp", "FLUTTER", self.sample_entities)
        ver_report = self.verification_adapter.verify_code_generation_report(gen_report)

        self.assertEqual(ver_report.status, "SUCCESS")
        self.assertTrue(ver_report.summary.compilation_passed)
        self.assertTrue(ver_report.summary.unit_tests_passed)
        self.assertTrue(ver_report.summary.integration_tests_passed)
        self.assertTrue(ver_report.summary.certified)

    # ------------------------------------------------------------------
    # TEST 2: React Verification
    # ------------------------------------------------------------------
    def test_react_verification(self):
        """Validates React project verification (npm test, tsc, eslint, compilation)."""
        gen_report = self.code_gen_adapter.generate_single_platform("WebOrderPortal", "REACT", self.sample_entities)
        ver_report = self.verification_adapter.verify_code_generation_report(gen_report)

        self.assertEqual(ver_report.status, "SUCCESS")
        self.assertTrue(ver_report.summary.compilation_passed)
        self.assertTrue(ver_report.summary.certified)

    # ------------------------------------------------------------------
    # TEST 3: .NET Verification
    # ------------------------------------------------------------------
    def test_dotnet_verification(self):
        """Validates ASP.NET Core project verification (dotnet build, dotnet test, compilation)."""
        gen_report = self.code_gen_adapter.generate_single_platform("OrderBackendService", "ASPNET", self.sample_entities)
        ver_report = self.verification_adapter.verify_code_generation_report(gen_report)

        self.assertEqual(ver_report.status, "SUCCESS")
        self.assertTrue(ver_report.summary.compilation_passed)
        self.assertTrue(ver_report.summary.certified)

    # ------------------------------------------------------------------
    # TEST 4: FastAPI Verification
    # ------------------------------------------------------------------
    def test_fastapi_verification(self):
        """Validates FastAPI project verification (pytest, ruff, mypy, compilation)."""
        gen_report = self.code_gen_adapter.generate_single_platform("OrderAIService", "FASTAPI", self.sample_entities)
        ver_report = self.verification_adapter.verify_code_generation_report(gen_report)

        self.assertEqual(ver_report.status, "SUCCESS")
        self.assertTrue(ver_report.summary.compilation_passed)
        self.assertTrue(ver_report.summary.certified)

    # ------------------------------------------------------------------
    # TEST 5: Broken Project Auto-Repair
    # ------------------------------------------------------------------
    def test_broken_project_auto_repair(self):
        """Validates automatic detection, repair, re-compilation, and re-testing for a broken project."""
        gen_report = self.code_gen_adapter.generate_single_platform("BrokenApp", "ASPNET", self.sample_entities)
        
        # Inject compilation & DI errors into generated project
        project = gen_report.generated_projects[0]
        project.files[0].content += "\n__COMPILATION_ERROR__\n__BROKEN_DI__\n"

        ver_report = self.verification_adapter.verify_single_project(project)

        self.assertEqual(ver_report.status, "SUCCESS")
        self.assertTrue(ver_report.summary.certified)
        self.assertGreater(len(ver_report.repair_actions), 0)
        self.assertGreater(ver_report.summary.repair_attempts_used, 0)
        self.assertTrue(all(r.applied_successfully for r in ver_report.repair_actions))

    # ------------------------------------------------------------------
    # TEST 6: Irreparable Project Blocking
    # ------------------------------------------------------------------
    def test_irreparable_project_blocking(self):
        """Validates quality gate blocking when a project contains irreparable errors."""
        gen_report = self.code_gen_adapter.generate_single_platform("FatalApp", "ASPNET", self.sample_entities)
        
        # Inject irreparable error marker into generated project
        project = gen_report.generated_projects[0]
        project.files[0].content += "\n__IRREPARABLE_ERROR__\n"

        ver_report = self.verification_adapter.verify_single_project(project)

        self.assertEqual(ver_report.status, "BLOCKED")
        self.assertFalse(ver_report.summary.certified)

    # ------------------------------------------------------------------
    # TEST 7: Full Stack Verification & Certification
    # ------------------------------------------------------------------
    def test_full_stack_verification(self):
        """Validates full stack multi-platform solution verification and final certification."""
        spec = CodeGenerationSpec(
            application_name="OmniEnterprise",
            target_platforms=["FLUTTER", "REACT", "ASPNET", "FASTAPI"],
            entities=self.sample_entities,
            database_type="PostgreSQL",
            auth_enabled=True
        )
        gen_report = self.code_gen_adapter.generate_code_for_spec(spec)
        ver_report = self.verification_adapter.verify_code_generation_report(gen_report)

        self.assertEqual(ver_report.status, "SUCCESS")
        self.assertTrue(ver_report.summary.certified)
        self.assertEqual(ver_report.quality_score, 100.0)
        self.assertTrue(ver_report.summary.compilation_passed)
        self.assertTrue(ver_report.summary.unit_tests_passed)
        self.assertTrue(ver_report.summary.integration_tests_passed)
        self.assertTrue(ver_report.summary.static_analysis_passed)
        self.assertIn("VERIFICATION PASSED AND CERTIFIED", ver_report.certification_summary)


if __name__ == "__main__":
    unittest.main()
