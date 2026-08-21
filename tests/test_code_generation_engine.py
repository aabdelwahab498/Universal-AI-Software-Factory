"""
Sprint 6.3 Automated Test Suite — Autonomous Code Generation Intelligence Engine
Tests single platform and full-stack code generation across Flutter, React, ASP.NET Core, FastAPI,
Database, Infrastructure, and Documentation.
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
    CodeGenerationReport,
)


class TestCodeGenerationEngine(unittest.TestCase):
    """
    Automated test suite for Sprint 6.3 Code Generation Engine.
    """

    def setUp(self):
        self.adapter = CodeGenerationPipelineAdapter()
        self.sample_entities = [
            DomainEntity(
                entity_name="Payment",
                fields=[
                    DomainEntityField(field_name="Amount", field_type="double", is_required=True),
                    DomainEntityField(field_name="Currency", field_type="string", is_required=True),
                    DomainEntityField(field_name="Status", field_type="string", is_required=True),
                ]
            ),
            DomainEntity(
                entity_name="Invoice",
                fields=[
                    DomainEntityField(field_name="InvoiceNumber", field_type="string", is_required=True),
                    DomainEntityField(field_name="TotalAmount", field_type="double", is_required=True),
                ]
            )
        ]

    # ------------------------------------------------------------------
    # TEST 1: Flutter Generation
    # ------------------------------------------------------------------
    def test_flutter_generation(self):
        """Validates autonomous Flutter Clean Architecture code generation."""
        report = self.adapter.generate_single_platform("MobileFinTech", "FLUTTER", self.sample_entities)
        
        self.assertEqual(report.status, "SUCCESS")
        self.assertEqual(report.validation_gate_status, "PASSED")
        self.assertGreater(report.total_files, 0)
        self.assertGreater(report.total_lines_of_code, 0)

        flutter_proj = next(p for p in report.generated_projects if p.platform == "FLUTTER")
        self.assertIsNotNone(flutter_proj.compilation_result)
        if flutter_proj.compilation_result:
            self.assertTrue(flutter_proj.compilation_result.is_successful)

        # Check key Clean Architecture files exist
        file_paths = [f.path for f in flutter_proj.files]
        self.assertIn("lib/main.dart", file_paths)
        self.assertIn("pubspec.yaml", file_paths)
        self.assertIn("lib/domain/entities/payment_entity.dart", file_paths)
        self.assertIn("lib/data/models/payment_model.dart", file_paths)
        self.assertIn("lib/presentation/cubits/payment_cubit.dart", file_paths)
        self.assertIn("lib/presentation/screens/payment_list_screen.dart", file_paths)

    # ------------------------------------------------------------------
    # TEST 2: React Generation
    # ------------------------------------------------------------------
    def test_react_generation(self):
        """Validates autonomous React + TypeScript web code generation."""
        report = self.adapter.generate_single_platform("WebFinTech", "REACT", self.sample_entities)
        
        self.assertEqual(report.status, "SUCCESS")
        self.assertEqual(report.validation_gate_status, "PASSED")
        self.assertGreater(report.total_files, 0)

        react_proj = next(p for p in report.generated_projects if p.platform == "REACT")
        self.assertIsNotNone(react_proj.compilation_result)
        if react_proj.compilation_result:
            self.assertTrue(react_proj.compilation_result.is_successful)

        file_paths = [f.path for f in react_proj.files]
        self.assertIn("package.json", file_paths)
        self.assertIn("src/App.tsx", file_paths)
        self.assertIn("src/api/client.ts", file_paths)
        self.assertIn("src/context/AuthContext.tsx", file_paths)
        self.assertIn("src/pages/PaymentListPage.tsx", file_paths)

    # ------------------------------------------------------------------
    # TEST 3: ASP.NET Core Generation
    # ------------------------------------------------------------------
    def test_aspnet_generation(self):
        """Validates autonomous ASP.NET Core Clean Architecture backend code generation."""
        report = self.adapter.generate_single_platform("BackendFinTech", "ASPNET", self.sample_entities)
        
        self.assertEqual(report.status, "SUCCESS")
        self.assertEqual(report.validation_gate_status, "PASSED")

        aspnet_proj = next(p for p in report.generated_projects if p.platform == "ASPNET")
        self.assertIsNotNone(aspnet_proj.compilation_result)
        if aspnet_proj.compilation_result:
            self.assertTrue(aspnet_proj.compilation_result.is_successful)

        file_paths = [f.path for f in aspnet_proj.files]
        self.assertIn("WebAPI/Program.cs", file_paths)
        self.assertIn("Domain/Entities/Payment.cs", file_paths)
        self.assertIn("Application/DTOs/PaymentDto.cs", file_paths)
        self.assertIn("Application/Services/PaymentApplicationService.cs", file_paths)
        self.assertIn("Infrastructure/Repositories/PaymentRepository.cs", file_paths)
        self.assertIn("WebAPI/Controllers/PaymentController.cs", file_paths)

    # ------------------------------------------------------------------
    # TEST 4: FastAPI Generation
    # ------------------------------------------------------------------
    def test_fastapi_generation(self):
        """Validates autonomous Python FastAPI microservice & AI agent code generation."""
        report = self.adapter.generate_single_platform("AIFinTech", "FASTAPI", self.sample_entities)
        
        self.assertEqual(report.status, "SUCCESS")
        self.assertEqual(report.validation_gate_status, "PASSED")

        fastapi_proj = next(p for p in report.generated_projects if p.platform == "FASTAPI")
        self.assertIsNotNone(fastapi_proj.compilation_result)
        if fastapi_proj.compilation_result:
            self.assertTrue(fastapi_proj.compilation_result.is_successful)

        file_paths = [f.path for f in fastapi_proj.files]
        self.assertIn("app/main.py", file_paths)
        self.assertIn("requirements.txt", file_paths)
        self.assertIn("app/routers/ai_agent_router.py", file_paths)
        self.assertIn("app/services/prompt_registry.py", file_paths)
        self.assertIn("app/schemas/payment_schema.py", file_paths)
        self.assertIn("app/routers/payment_router.py", file_paths)

    # ------------------------------------------------------------------
    # TEST 5: Full Stack Generation
    # ------------------------------------------------------------------
    def test_full_stack_generation(self):
        """Validates full-stack code generation across Flutter, React, ASP.NET Core, FastAPI, DB, & Infra."""
        spec = CodeGenerationSpec(
            application_name="EnterpriseSuite",
            target_platforms=["FLUTTER", "REACT", "ASPNET", "FASTAPI"],
            entities=self.sample_entities,
            database_type="PostgreSQL",
            auth_enabled=True
        )

        report = self.adapter.generate_code_for_spec(spec)

        self.assertEqual(report.status, "SUCCESS")
        self.assertEqual(report.validation_gate_status, "PASSED")
        self.assertEqual(report.compilation_readiness_score, 100.0)
        self.assertEqual(report.architecture_compliance_score, 100.0)

        # Check all platforms generated
        platforms_generated = {p.platform for p in report.generated_projects}
        self.assertIn("FLUTTER", platforms_generated)
        self.assertIn("REACT", platforms_generated)
        self.assertIn("ASPNET", platforms_generated)
        self.assertIn("FASTAPI", platforms_generated)
        self.assertIn("DATABASE", platforms_generated)
        self.assertIn("INFRASTRUCTURE", platforms_generated)
        self.assertIn("DOCS", platforms_generated)

        # Ensure zero empty files
        for proj in report.generated_projects:
            for f in proj.files:
                self.assertGreater(len(f.content.strip()), 0, f"File {f.path} is empty!")
                self.assertNotIn("// TODO", f.content)
                self.assertNotIn("# TODO", f.content)


if __name__ == "__main__":
    unittest.main()
