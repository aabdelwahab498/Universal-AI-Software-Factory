"""
Tests for Software Generation Engine v0.19.0.
Validates autonomous software generation pipeline across planning, architecture, backend,
frontend, AI services, database, APIs, testing, infrastructure, documentation, code intelligence,
quality pipeline (SecurityEngine, KnowledgeEngine, ReviewEngine, EvolutionEngine), incremental regeneration, and generation memory.
"""

import unittest
import tempfile
import shutil
from pathlib import Path
import sys

workspace_dir = Path(__file__).resolve().parent.parent
gen_dir = workspace_dir / "factory-generation"
runtime_dir = workspace_dir / "factory-runtime"

for p in [str(gen_dir), str(workspace_dir), str(runtime_dir)]:
    if p not in sys.path:
        sys.path.insert(0, p)

try:
    from factory_generation.generation_engine import GenerationEngine
    from factory_generation.generation_core.generation_context import GenerationContext
    from factory_generation.generation_intelligence.naming_engine import NamingEngine
    from factory_generation.generation_intelligence.scaffold_engine import ScaffoldEngine
except ImportError:
    from generation_engine import GenerationEngine
    from generation_core.generation_context import GenerationContext
    from generation_intelligence.naming_engine import NamingEngine
    from generation_intelligence.scaffold_engine import ScaffoldEngine


class TestGenerationEngine(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.temp_path = Path(self.temp_dir)
        self.engine = GenerationEngine()

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    # ------------------------------------------------------------------
    # 1. Generation Core & Planning
    # ------------------------------------------------------------------
    def test_core_and_planning_engine(self):
        ctx = GenerationContext(project_name="FinTechSaaS", language="csharp", backend_framework="aspnet")
        self.assertTrue(self.engine.registry.is_language_supported(ctx.language))
        self.assertTrue(self.engine.registry.is_framework_supported(ctx.backend_framework))

        plan = self.engine.solution_planner.create_solution_plan("Automated FinTech SaaS")
        self.assertEqual(plan["system_type"], "Multi-Tenant Cloud Platform")

        wbs = self.engine.project_breakdown.generate_wbs("FinTechSaaS")
        self.assertGreater(len(wbs["modules"]), 0)

        epics = self.engine.epic_generator.generate_epics("FinTechSaaS")
        self.assertGreater(len(epics), 0)

        stories = self.engine.story_generator.generate_stories(epics[0]["epic_id"])
        self.assertGreater(len(stories), 0)

        tasks = self.engine.task_generator.generate_tasks(stories[0]["story_id"])
        self.assertGreater(len(tasks), 0)

    # ------------------------------------------------------------------
    # 2. System Architecture Generator
    # ------------------------------------------------------------------
    def test_architecture_generator(self):
        arch = self.engine.system_architect.design_system_architecture("FinTechSaaS")
        self.assertIn("Presentation Layer", arch["layers"])

        services = self.engine.service_generator.generate_service_boundaries()
        self.assertGreater(len(services), 0)

        bounded = self.engine.domain_generator.generate_bounded_contexts()
        self.assertGreater(len(bounded["bounded_contexts"]), 0)

        eda = self.engine.event_architect.design_event_architecture()
        self.assertGreater(len(eda["topics"]), 0)

    # ------------------------------------------------------------------
    # 3. Backend & Frontend Code Generators
    # ------------------------------------------------------------------
    def test_backend_and_frontend_generators(self):
        # Backend (FastAPI, ASP.NET, NestJS)
        be_fastapi = self.engine.backend_generator.generate_backend("fastapi", "python")
        self.assertIn("main.py", be_fastapi)

        be_aspnet = self.engine.backend_generator.generate_backend("aspnet", "csharp")
        self.assertIn("Program.cs", be_aspnet)

        ctrl = self.engine.controller_generator.generate_controller("Payment")
        self.assertIn("Payment", ctrl)

        # Frontend (React, Flutter)
        fe_react = self.engine.frontend_generator.generate_frontend("react")
        self.assertIn("src/App.tsx", fe_react)

        fe_flutter = self.engine.frontend_generator.generate_frontend("flutter")
        self.assertIn("lib/main.dart", fe_flutter)

        page = self.engine.page_generator.generate_page("Analytics")
        self.assertIn("AnalyticsPage", page)

    # ------------------------------------------------------------------
    # 4. AI & Database Generators
    # ------------------------------------------------------------------
    def test_ai_and_database_generators(self):
        # AI
        agent_code = self.engine.agent_generator.generate_agent_class("FinancialCopilot")
        self.assertIn("FinancialCopilot", agent_code)

        rag_code = self.engine.rag_generator.generate_rag_pipeline()
        self.assertIn("VectorRAGPipeline", rag_code)

        # Database
        pg_schema = self.engine.schema_generator.generate_schema("postgresql")
        self.assertIn("CREATE TABLE users", pg_schema)

        mongo_schema = self.engine.schema_generator.generate_schema("mongodb")
        self.assertIn("createCollection", mongo_schema)

        mig = self.engine.migration_generator.generate_migration_script("V1_0__Init")
        self.assertIn("CREATE TABLE", mig)

    # ------------------------------------------------------------------
    # 5. API, Testing & Infrastructure Generators
    # ------------------------------------------------------------------
    def test_api_testing_and_infrastructure(self):
        # API
        openapi = self.engine.openapi_generator.generate_openapi_spec("FinTech API")
        self.assertEqual(openapi["info"]["title"], "FinTech API")

        proto = self.engine.grpc_generator.generate_proto_definition("PaymentService")
        self.assertIn("service PaymentService", proto)

        # Testing
        unit_test = self.engine.unit_test_generator.generate_unit_tests("payment_service")
        self.assertIn("unittest.TestCase", unit_test)

        # Infrastructure
        df = self.engine.docker_generator.generate_dockerfile("python")
        self.assertIn("FROM python", df)

        k8s = self.engine.kubernetes_generator.generate_k8s_deployment("fintech-api")
        self.assertIn("kind: Deployment", k8s)

        tf = self.engine.terraform_generator.generate_terraform_main("aws")
        self.assertIn("provider \"aws\"", tf)

    # ------------------------------------------------------------------
    # 6. Quality Pipeline & SecurityEngine Verification
    # ------------------------------------------------------------------
    def test_quality_pipeline_and_security(self):
        manifest = {
            "main.py": "print('hello')",
            "README.md": "# Docs",
            "tests/test_main.py": "def test_pass(): assert True"
        }
        completeness = self.engine.generation_validator.validate_repository_completeness(manifest)
        self.assertTrue(completeness["valid"])

        sec_val = self.engine.security_validator.validate_code_security(manifest)
        self.assertTrue(sec_val["passed"])

        audit = self.engine.quality_pipeline_validator.audit_and_accept_generated_artifacts(manifest)
        self.assertTrue(audit["accepted"])

    # ------------------------------------------------------------------
    # 7. Incremental Regeneration & Smart Merging
    # ------------------------------------------------------------------
    def test_incremental_regeneration_and_merging(self):
        changes = self.engine.change_detector.detect_changes({"auth": True}, {"auth": True, "billing": True})
        self.assertIn("billing", changes)

        impacted = self.engine.impact_generator.analyze_impact(changes)
        self.assertIn("src/controllers/billing_controller.py", impacted)

        existing = "print('base')\n# CUSTOM_USER_CODE_BEGIN\nprint('custom')\n# CUSTOM_USER_CODE_END"
        merged = self.engine.merge_generator.merge_code(existing, "print('new_gen')")
        self.assertIn("print('custom')", merged)

    # ------------------------------------------------------------------
    # 8. Intelligence & Scaffold Engine
    # ------------------------------------------------------------------
    def test_intelligence_and_scaffolding(self):
        naming = NamingEngine()
        self.assertEqual(naming.to_pascal_case("user_account_service"), "UserAccountService")
        self.assertEqual(naming.to_snake_case("UserAccountService"), "user_account_service")

        scaffold = ScaffoldEngine()
        manifest = {"src/app.py": "print('app')"}
        created = scaffold.scaffold_repository_tree(self.temp_path, manifest)
        self.assertTrue(Path(created[0]).exists())

    # ------------------------------------------------------------------
    # 9. End-to-End Autonomous Generation Execution
    # ------------------------------------------------------------------
    def test_e2e_autonomous_software_generation(self):
        ctx = GenerationContext(
            project_name="AutonomousSaaS",
            business_idea="AI-Powered Accounting SaaS",
            language="python",
            backend_framework="fastapi",
            frontend_framework="react",
            database_type="postgresql"
        )

        result = self.engine.generate_full_software_system(ctx)
        self.assertEqual(result["status"], "ACCEPTED")
        self.assertEqual(result["project_name"], "AutonomousSaaS")
        self.assertGreater(result["manifest"]["total_files"], 5)
        self.assertTrue(result["quality_audit"]["accepted"])


if __name__ == "__main__":
    unittest.main()
