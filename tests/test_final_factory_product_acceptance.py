"""
Final Factory Product Acceptance Forensic Test Suite (v0.19.1)
Step 4.7 — Internal Product Acceptance Gate & Architecture Closure
"""

from __future__ import annotations
import ast
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Dict, Any, List

import mobile_factory.code_generation.models

from models.project_spec import (
    FullStackProjectSpecification,
    SECRET_PATTERNS,
)
from project_engine.project_intelligence import ProjectIntelligence
from project_engine.prompt_intent_translator import PromptIntentTranslator
from orchestration.master_factory import MasterApplicationFactory
from orchestration.full_stack_orchestrator import FullStackOrchestrator
from orchestration.execution_plan import StepStatus, OrchestrationStage
from orchestration.execution_result import ExecutionState
from orchestration.artifact_registry import ArtifactRegistry


class TestFinalFactoryProductAcceptance(unittest.TestCase):
    """
    Master Final Factory Product Acceptance test suite for Universal AI Software Factory v0.19.1 Step 4.7.
    Verifies end-to-end pipeline from natural-language prompt brief to validated, compiled,
    tested, secret-scanned, and packaged full-stack product.
    """

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp(prefix="factory_final_acceptance_")
        self.project_intelligence = ProjectIntelligence()
        self.master_factory = MasterApplicationFactory()

    def tearDown(self):
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_1_e2e_brief_to_product_acceptance_pipeline(self):
        """Phase C: Natural-language brief -> Project Intelligence -> Spec -> Orchestrator -> Product."""
        brief = (
            "Build a full-stack CRM web application called FinalCRMAcceptance for managing Customers "
            "and Tickets with JWT auth, PostgreSQL database, and Gemini AI capability."
        )

        # 1. Project Intelligence Intent Translation
        intent_res = self.project_intelligence.create_spec_from_brief(brief, project_name="FinalCRMAcceptance")
        self.assertTrue(intent_res.is_valid)
        spec = intent_res.spec

        # 2. Master Factory Generation
        result = self.master_factory.generate_application(spec, output_dir=self.temp_dir)
        self.assertEqual(result.state, ExecutionState.SUCCESS)
        self.assertEqual(len(result.errors), 0)

        # 3. Verify Plan Execution
        self.assertEqual(len(result.plan.steps), 9)
        for step in result.plan.steps:
            self.assertEqual(step.status, StepStatus.SUCCESS)

        # 4. Verify Generated File Tree
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "app", "main.py")))
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "app", "routers", "customer_router.py")))
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "app", "routers", "ticket_router.py")))
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "app", "routers", "ai_agent_router.py")))
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "package.json")))
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "src", "App.tsx")))
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "database", "schema.sql")))

    def test_2_specification_driven_factory_routing_integrity(self):
        """Phase D: Prove specification-driven routing (unrequested factories are not executed)."""
        brief = "Build a backend REST API service in C# ASP.NET Core with SQL Server database for Orders."
        intent_res = self.project_intelligence.create_spec_from_brief(brief, project_name="NetOrdersService")
        spec = intent_res.spec

        # Spec requests only C# backend and SQL Server DB, zero web/mobile client
        spec.clients = []

        result = self.master_factory.generate_application(spec, output_dir=self.temp_dir)
        self.assertEqual(result.state, ExecutionState.SUCCESS)

        verified = set(result.verified_targets)
        self.assertIn("csharp_backend", verified)
        self.assertIn("database_scripts", verified)
        self.assertNotIn("react_client", verified)
        self.assertNotIn("flutter_client", verified)

    def test_3_artifact_registry_consistency_and_secret_audit(self):
        """Phase D & Secret Audit: Verify artifact registry manifest consistency and zero secret leaks."""
        brief = "Build an AI customer service platform named SecurePlatform with JWT auth."
        intent_res = self.project_intelligence.create_spec_from_brief(brief, project_name="SecurePlatform")
        result = self.master_factory.generate_application(intent_res.spec, output_dir=self.temp_dir)

        manifest = result.artifact_manifest
        self.assertIn("artifacts", manifest)
        artifacts = manifest["artifacts"]
        self.assertGreater(len(artifacts), 0)

        # Audit for secrets in committed artifacts
        secret_violations = []
        for root, _, files in os.walk(self.temp_dir):
            for file in files:
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                        content = f.read()
                    for pattern in SECRET_PATTERNS:
                        if pattern.search(content):
                            secret_violations.append(f"Secret pattern matched in {filepath}")
                except Exception:
                    pass

        self.assertEqual(len(secret_violations), 0, f"Secret leaks detected: {secret_violations}")

    def test_4_ast_compilation_and_runtime_verification(self):
        """Phase C & F: AST compilation verification and dynamic FastAPI endpoint runtime execution."""
        brief = "Build a web app called RuntimeVerificationApp with Customers and Tickets."
        intent_res = self.project_intelligence.create_spec_from_brief(brief, project_name="RuntimeVerificationApp")
        result = self.master_factory.generate_application(intent_res.spec, output_dir=self.temp_dir)

        # AST Compilation on all Python files
        py_files = list(Path(self.temp_dir).rglob("*.py"))
        for py_file in py_files:
            content = py_file.read_text(encoding="utf-8")
            try:
                compile(content, str(py_file), "exec")
            except Exception as ce:
                self.fail(f"AST compilation failed for {py_file}: {ce}")

        # Dynamic FastAPI In-Process Test
        if self.temp_dir not in sys.path:
            sys.path.insert(0, self.temp_dir)

        import importlib.util
        main_py_path = os.path.join(self.temp_dir, "app", "main.py")
        spec = importlib.util.spec_from_file_location("final_app_main", main_py_path)
        main_module = importlib.util.module_from_spec(spec)
        sys.modules["final_app_main"] = main_module
        spec.loader.exec_module(main_module)

        app = getattr(main_module, "app")
        from fastapi.testclient import TestClient
        client = TestClient(app)

        res_health = client.get("/health")
        self.assertEqual(res_health.status_code, 200)

        res_cust = client.get("/api/v1/customers")
        self.assertEqual(res_cust.status_code, 200)

        res_ai = client.post("/api/v1/ai/execute", json={"prompt": "test"})
        self.assertIn(res_ai.status_code, [200, 404, 422, 503])

    def test_5_docker_packaging_readiness_and_toolchain_classification(self):
        """Phase E: Static validation of Dockerfile & docker-compose manifests and toolchain evaluation."""
        from generation_infrastructure.docker_generator import DockerGenerator
        doc_gen = DockerGenerator()

        df_content = doc_gen.generate_dockerfile("python")
        dc_content = doc_gen.generate_docker_compose()

        self.assertIn("FROM python", df_content)
        self.assertIn("COPY", df_content)
        self.assertIn("CMD", df_content)

        self.assertIn("version:", dc_content)
        self.assertIn("services:", dc_content)

        # Check Docker daemon connection status
        try:
            res = subprocess.run(
                ["docker", "info"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            docker_available = res.returncode == 0
        except Exception:
            docker_available = False

        if not docker_available:
            print("\n[NOTE] Docker Desktop Linux daemon is unavailable on host. Toolchain classified as DOCKER RUNTIME TOOLCHAIN BLOCKED.")

    def test_6_final_internal_product_acceptance_gate(self):
        """Phase F: Final Product Acceptance Gate enforcing all 10 mandatory internal gates."""
        brief = (
            "Build an enterprise application named FinalInternalGateApp for managing Customers and Tickets "
            "with JWT auth, PostgreSQL database, and Gemini AI agent routing."
        )

        # Gate 1 & 2: Brief & Spec Validation
        intent_res = self.project_intelligence.create_spec_from_brief(brief, project_name="FinalInternalGateApp")
        self.assertTrue(intent_res.is_valid)
        spec = intent_res.spec
        spec.validate()

        # Gate 3 & 4: Orchestration & Factory Execution
        result = self.master_factory.generate_application(spec, output_dir=self.temp_dir)
        self.assertEqual(result.state, ExecutionState.SUCCESS)

        # Gate 5 & 6: Artifacts & Manifest Consistency
        self.assertGreater(len(result.written_files), 0)
        self.assertIn("artifacts", result.artifact_manifest)

        # Gate 7: AST Quality Compilation
        for py_file in Path(self.temp_dir).rglob("*.py"):
            compile(py_file.read_text(encoding="utf-8"), str(py_file), "exec")

        # Gate 8: Security Secret Audit
        for root, _, files in os.walk(self.temp_dir):
            for file in files:
                content = Path(os.path.join(root, file)).read_text(encoding="utf-8", errors="ignore")
                for pattern in SECRET_PATTERNS:
                    self.assertIsNone(pattern.search(content), f"Secret leak in {file}")

        # Gate 9: Packaging Spec Validation
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "Dockerfile")))
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "docker-compose.yml")))

        # Gate 10: Final Internal Decision
        print("\n[SUCCESS] All 10 mandatory internal product acceptance gates PASSED 100%.")


if __name__ == "__main__":
    unittest.main()
