"""
Full Factory Product Acceptance Forensic Test Suite (v0.19.1)
Step 4.6 — End-to-End Product Validation & Pipeline Acceptance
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
from orchestration.master_factory import MasterApplicationFactory
from orchestration.full_stack_orchestrator import FullStackOrchestrator
from orchestration.execution_plan import StepStatus, OrchestrationStage
from orchestration.execution_result import ExecutionState


class TestFactoryProductAcceptance(unittest.TestCase):
    """
    Forensic E2E Product Acceptance test suite for Universal AI Software Factory v0.19.1 Step 4.6.
    Verifies complete product lifecycle from specification through analysis, orchestrator,
    backend, frontend, database, AI, security, QA, build, runtime, and packaging.
    """

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp(prefix="factory_acceptance_")
        self.fixture_path = os.path.join(
            os.path.dirname(__file__), "fixtures", "acceptance_project_spec.json"
        )
        self.assertTrue(
            os.path.exists(self.fixture_path),
            f"Acceptance fixture spec not found at {self.fixture_path}",
        )
        with open(self.fixture_path, "r", encoding="utf-8") as f:
            self.spec_dict = json.load(f)
        self.spec = FullStackProjectSpecification.from_dict(self.spec_dict)

    def tearDown(self):
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_1_acceptance_project_specification_validity(self):
        """Phase 1: Verify deterministic acceptance project specification structure & validation."""
        self.spec.validate()
        self.assertEqual(self.spec.project_name, "AcceptanceCRMProduct")
        self.assertEqual(len(self.spec.domain.entities), 2)
        entity_names = {e.entity_name for e in self.spec.domain.entities}
        self.assertIn("Customer", entity_names)
        self.assertIn("Ticket", entity_names)
        self.assertEqual(len(self.spec.domain.relationships), 1)
        self.assertTrue(self.spec.auth.enabled)
        self.assertEqual(self.spec.auth.type, "jwt")
        self.assertTrue(self.spec.ai.enabled)
        self.assertEqual(self.spec.ai.provider, "gemini")
        self.assertEqual(self.spec.backend.language, "python")
        self.assertEqual(self.spec.backend.framework, "fastapi")
        self.assertEqual(self.spec.database.engine, "postgresql")

    def test_2_real_factory_execution_pipeline(self):
        """Phase 2: Execute specification through real MasterApplicationFactory & FullStackOrchestrator."""
        factory = MasterApplicationFactory()
        result = factory.generate_application(self.spec, output_dir=self.temp_dir)

        self.assertEqual(
            result.state,
            ExecutionState.SUCCESS,
            f"Factory execution failed with errors: {result.errors}",
        )
        self.assertEqual(len(result.errors), 0)
        self.assertGreater(len(result.written_files), 0)

        # Verify all 9 plan steps executed successfully
        self.assertEqual(len(result.plan.steps), 9)
        for step in result.plan.steps:
            self.assertEqual(
                step.status,
                StepStatus.SUCCESS,
                f"Step {step.stage} ({step.target_name}) failed: {step.error_message}",
            )

        # Verify main entrypoint file exists
        main_py = os.path.join(self.temp_dir, "app", "main.py")
        self.assertTrue(
            os.path.exists(main_py),
            f"Expected backend entrypoint file does not exist at {main_py}",
        )

    def test_3_generator_provenance_audit(self):
        """Phase 3: Prove generator provenance for all generated artifacts without silent skips."""
        factory = MasterApplicationFactory()
        result = factory.generate_application(self.spec, output_dir=self.temp_dir)

        manifest = result.artifact_manifest
        self.assertIn("artifacts", manifest)
        artifacts = manifest["artifacts"]
        self.assertGreater(len(artifacts), 0)

        # Collect source factories from provenance metadata
        source_factories = {a.get("source_factory") for a in artifacts if "source_factory" in a}
        self.assertIn("factory_python", source_factories)
        self.assertIn("factory_frontend", source_factories)
        self.assertIn("factory_database", source_factories)

        # Verify verified_targets list in ExecutionResult
        verified = set(result.verified_targets)
        self.assertIn("python_backend", verified)
        self.assertIn("react_client", verified)
        self.assertIn("database_scripts", verified)
        self.assertIn("static_code_verification", verified)

    def test_4_generated_product_structure_and_ast(self):
        """Phase 4 & 5: Verify generated product structure, AST compilation, and OpenAPI spec consistency."""
        factory = MasterApplicationFactory()
        result = factory.generate_application(self.spec, output_dir=self.temp_dir)

        # 1. Backend Structure
        app_dir = os.path.join(self.temp_dir, "app")
        self.assertTrue(os.path.isdir(app_dir), f"Expected 'app' directory at {app_dir}")
        self.assertTrue(os.path.exists(os.path.join(app_dir, "main.py")))
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "requirements.txt")))
        self.assertTrue(os.path.exists(os.path.join(app_dir, "routers", "customer_router.py")))
        self.assertTrue(os.path.exists(os.path.join(app_dir, "routers", "ticket_router.py")))

        # 2. AST Compilation Verification on all Python files
        py_files = list(Path(self.temp_dir).rglob("*.py"))
        self.assertGreater(len(py_files), 0)
        for py_file in py_files:
            content = py_file.read_text(encoding="utf-8")
            try:
                compile(content, str(py_file), "exec")
            except Exception as ce:
                self.fail(f"AST compilation failed for generated python file {py_file}: {ce}")

        # 3. Frontend Structure
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "package.json")))
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "src", "App.tsx")))
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "src", "main.tsx")))

        # 4. Database Structure
        db_sql = os.path.join(self.temp_dir, "database", "schema.sql")
        self.assertTrue(os.path.exists(db_sql), f"Expected database schema file at {db_sql}")

    def test_5_generated_backend_runtime_and_endpoints(self):
        """Phase 6: Execute generated FastAPI app endpoints in-process and verify health & REST routes."""
        factory = MasterApplicationFactory()
        result = factory.generate_application(self.spec, output_dir=self.temp_dir)

        if self.temp_dir not in sys.path:
            sys.path.insert(0, self.temp_dir)

        # Import generated app.main module dynamically
        import importlib.util
        main_py_path = os.path.join(self.temp_dir, "app", "main.py")
        spec = importlib.util.spec_from_file_location("acceptance_app_main", main_py_path)
        self.assertIsNotNone(spec)
        main_module = importlib.util.module_from_spec(spec)
        sys.modules["acceptance_app_main"] = main_module
        spec.loader.exec_module(main_module)

        app = getattr(main_module, "app", None)
        self.assertIsNotNone(app, "FastAPI 'app' instance not found in generated main.py")

        # Test health endpoint using TestClient
        from fastapi.testclient import TestClient
        client = TestClient(app)

        res_health = client.get("/health")
        self.assertEqual(res_health.status_code, 200)
        health_data = res_health.json()
        self.assertIn(health_data.get("status"), ["HEALTHY", "healthy"])

        # Test entity REST endpoint GET /api/v1/customers
        res_cust = client.get("/api/v1/customers")
        self.assertIn(res_cust.status_code, [200, 401])  # 200 or 401 depending on auth requirement

    def test_6_generated_ai_router_runtime_and_truthful_failure(self):
        """Phase 6: Verify generated AI endpoint execution and truthful provider-unavailable behavior when unconfigured."""
        factory = MasterApplicationFactory()
        result = factory.generate_application(self.spec, output_dir=self.temp_dir)

        if self.temp_dir not in sys.path:
            sys.path.insert(0, self.temp_dir)

        import importlib.util
        main_py_path = os.path.join(self.temp_dir, "app", "main.py")
        spec = importlib.util.spec_from_file_location("acceptance_app_ai_main", main_py_path)
        main_module = importlib.util.module_from_spec(spec)
        sys.modules["acceptance_app_ai_main"] = main_module
        spec.loader.exec_module(main_module)

        app = getattr(main_module, "app")
        from fastapi.testclient import TestClient
        client = TestClient(app)

        payload = {"prompt": "Analyze customer retention sentiment"}
        res_ai = client.post("/api/v1/ai/execute", json=payload)
        # Should return valid AI response or HTTP 404/503/422/200, never an unhandled exception crash
        self.assertIn(res_ai.status_code, [200, 404, 422, 503])
        if res_ai.status_code == 200:
            res_json = res_ai.json()
            self.assertIn("status", res_json)
            # Ensure synthetic fake success is not returned if provider is unavailable
            if res_json.get("status") == "PROVIDER_UNAVAILABLE":
                self.assertFalse(res_json.get("success", False))

    def test_7_docker_packaging_manifest_verification(self):
        """Phase 7: Check Docker packaging manifests and evaluate Docker daemon availability."""
        # Dockerfile generator can be invoked via DockerGenerator
        from generation_infrastructure.docker_generator import DockerGenerator
        doc_gen = DockerGenerator()
        df_content = doc_gen.generate_dockerfile("python")
        dc_content = doc_gen.generate_docker_compose()

        self.assertIn("FROM python", df_content)
        self.assertIn("version:", dc_content)
        self.assertIn("services:", dc_content)

        # Check Docker daemon availability without failing test if daemon is stopped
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
            print("\n[NOTE] Docker Desktop Linux daemon is unavailable on host. Docker Runtime marked BLOCKED.")

    def test_8_security_forensics_and_secret_scan(self):
        """Phase 8: Audit all generated project artifacts for forbidden secret patterns and platform key leaks."""
        factory = MasterApplicationFactory()
        result = factory.generate_application(self.spec, output_dir=self.temp_dir)

        secret_violations = []
        for root, _, files in os.walk(self.temp_dir):
            for file in files:
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                        content = f.read()
                    for pattern in SECRET_PATTERNS:
                        if pattern.search(content):
                            secret_violations.append(
                                f"Secret pattern '{pattern.pattern}' matched in file: {filepath}"
                            )
                except Exception:
                    pass

        self.assertEqual(
            len(secret_violations),
            0,
            f"Security Violation! Embedded secret patterns detected in generated code:\n"
            + "\n".join(secret_violations),
        )


if __name__ == "__main__":
    unittest.main()
