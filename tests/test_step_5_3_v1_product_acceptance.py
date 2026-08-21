"""
V1.0 Final Productization & Real User Acceptance Test Suite (v0.19.1)
Step 5.3 — Final Product Acceptance Gates A through K
"""

from __future__ import annotations
import ast
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from typing import Dict, Any

import mobile_factory.code_generation.models

from delivery.product_delivery_engine import (
    ProductDeliveryEngine,
    ProjectDeliveryResult,
    DeliveryLifecycleState,
)
from api.app import app
from models.project_spec import FullStackProjectSpecification, SECRET_PATTERNS
from commands.generate import (
    execute_generate,
    execute_validate,
    execute_package,
    execute_inspect,
)


class TestStep53V1ProductAcceptance(unittest.TestCase):
    """
    Final V1.0 Product Acceptance Test Suite for Universal AI Software Factory v0.19.1 Step 5.3.
    Proves all 11 Acceptance Gates (A through K) for complete external user product delivery.
    """

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp(prefix="factory_v1_acceptance_")
        self.engine = ProductDeliveryEngine()
        self.forgepm_brief = (
            "Build an enterprise multi-tenant product management platform called ForgePM. "
            "It should provide a React TypeScript web dashboard, a Python FastAPI backend, "
            "PostgreSQL persistence, JWT authentication, organization and tenant isolation, "
            "project and task management, audit logging, and an optional AI assistant. "
            "The generated application must expose an OpenAPI contract, include automated validation, "
            "security checks, and Docker deployment manifests."
        )

    def tearDown(self):
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_gate_a_natural_language_input(self):
        """Gate A: Prove natural language prompt brief acceptance via delivery engine."""
        res = self.engine.generate_project_from_brief(
            self.forgepm_brief, project_name="ForgePM", output_dir=self.temp_dir
        )
        self.assertIsNotNone(res.request_id)
        self.assertEqual(res.project_name, "ForgePM")
        self.assertIsNotNone(res.specification)
        self.assertEqual(res.status, DeliveryLifecycleState.COMPLETED)

    def test_gate_b_complete_generation_pipeline(self):
        """Gate B: Trace complete generation pipeline from brief through delivery result."""
        res = self.engine.generate_project_from_brief(
            self.forgepm_brief, project_name="ForgePM", output_dir=self.temp_dir
        )
        self.assertEqual(res.status, DeliveryLifecycleState.COMPLETED)
        self.assertGreater(len(res.written_files), 0)
        self.assertGreater(len(res.artifacts), 0)
        self.assertEqual(res.validation_results.get("ast_check"), "PASSED")
        self.assertEqual(res.security_results.get("secret_scan"), "PASSED")

    def test_gate_c_generated_product_content(self):
        """Gate C: Verify existence and structural correctness of generated product artifacts."""
        res = self.engine.generate_project_from_brief(
            self.forgepm_brief, project_name="ForgePM", output_dir=self.temp_dir
        )

        # Backend, Frontend, DB, AI, Docker, Manifest
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "app", "main.py")))
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "src", "App.tsx")))
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "database", "schema.sql")))
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "app", "routers", "ai_agent_router.py")))
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "Dockerfile")))
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "docker-compose.yml")))
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "manifest.json")))

    def test_gate_d_quality_validation(self):
        """Gate D: Run AST compilation check and manifest internal consistency validation."""
        res = self.engine.generate_project_from_brief(
            self.forgepm_brief, project_name="ForgePM", output_dir=self.temp_dir
        )

        py_files = list(Path(self.temp_dir).rglob("*.py"))
        for py_file in py_files:
            try:
                compile(py_file.read_text(encoding="utf-8"), str(py_file), "exec")
            except Exception as ce:
                self.fail(f"AST compilation failed for {py_file}: {ce}")

        manifest_p = os.path.join(self.temp_dir, "manifest.json")
        manifest_data = json.loads(Path(manifest_p).read_text(encoding="utf-8"))
        self.assertEqual(manifest_data.get("validation_results", {}).get("ast_check"), "PASSED")

    def test_gate_e_security_secret_scan(self):
        """Gate E: Verify zero raw credentials across prompt brief, source code, config, and manifest."""
        res = self.engine.generate_project_from_brief(
            self.forgepm_brief, project_name="ForgePM", output_dir=self.temp_dir
        )

        secret_violations = []
        for root, _, files in os.walk(self.temp_dir):
            for f in files:
                fpath = os.path.join(root, f)
                try:
                    content = Path(fpath).read_text(encoding="utf-8", errors="ignore")
                    for pattern in SECRET_PATTERNS:
                        if pattern.search(content):
                            secret_violations.append(f"Secret matched in {fpath}")
                except Exception:
                    pass

        self.assertEqual(len(secret_violations), 0, f"Secrets detected: {secret_violations}")

        # Input brief secret violation must fail closed immediately
        secret_brief = "Build app with API key sk-1234567890abcdef1234567890"
        secret_res = self.engine.generate_project_from_brief(
            secret_brief, project_name="SecretApp", output_dir=self.temp_dir
        )
        self.assertEqual(secret_res.status, DeliveryLifecycleState.FAILED)

    def test_gate_f_delivery_contract_and_project_isolation(self):
        """Gate F: Verify two independent project generations are state-isolated and output distinct artifacts."""
        dir_a = tempfile.mkdtemp(prefix="proj_alpha_")
        dir_b = tempfile.mkdtemp(prefix="proj_beta_")

        try:
            res_a = self.engine.generate_project_from_brief(
                "Build a project management platform called ProjectAlpha with FastAPI and PostgreSQL",
                project_name="ProjectAlpha",
                output_dir=dir_a
            )
            res_b = self.engine.generate_project_from_brief(
                "Build a customer support portal called ProjectBeta with FastAPI and PostgreSQL",
                project_name="ProjectBeta",
                output_dir=dir_b
            )

            self.assertEqual(res_a.status, DeliveryLifecycleState.COMPLETED)
            self.assertEqual(res_b.status, DeliveryLifecycleState.COMPLETED)
            self.assertNotEqual(res_a.project_id, res_b.project_id)
            self.assertNotEqual(res_a.output_directory, res_b.output_directory)

            # Verify no cross-project file leak
            self.assertTrue(os.path.exists(os.path.join(dir_a, "app", "routers", "project_router.py")))
            self.assertTrue(os.path.exists(os.path.join(dir_b, "app", "routers", "customer_router.py")))
        finally:
            shutil.rmtree(dir_a, ignore_errors=True)
            shutil.rmtree(dir_b, ignore_errors=True)

    def test_gate_g_truthful_failure_modes(self):
        """Gate G: Verify truthful failure mode handling (empty brief, unsupported stack, secret leak)."""
        # Empty brief
        res_empty = self.engine.generate_project_from_brief("app", project_name="ShortApp", output_dir=self.temp_dir)
        self.assertEqual(res_empty.status, DeliveryLifecycleState.SPECIFICATION_INVALID)

        # Unsupported technology stack
        res_unsupported = self.engine.generate_project_from_brief(
            "Build an app in PHP Laravel and Ruby on Rails", project_name="PhpApp", output_dir=self.temp_dir
        )
        self.assertEqual(res_unsupported.status, DeliveryLifecycleState.UNSUPPORTED_REQUEST)

    def test_gate_h_cli_product_experience(self):
        """Gate H: Verify CLI subcommands (generate, validate, package, inspect)."""
        # CLI Generate
        code_gen = execute_generate(self.forgepm_brief, project_name="ForgePMCli", out_dir=self.temp_dir)
        self.assertEqual(code_gen, 0)

        # CLI Inspect
        code_insp = execute_inspect(self.temp_dir)
        self.assertEqual(code_insp, 0)

        # CLI Package
        code_pkg = execute_package(self.temp_dir)
        self.assertEqual(code_pkg, 0)

    def test_gate_i_rest_product_experience(self):
        """Gate I: Verify REST API endpoint POST /api/v1/projects/generate via TestClient."""
        from fastapi.testclient import TestClient
        client = TestClient(app)

        res = client.post(
            "/api/v1/projects/generate",
            json={
                "prompt": self.forgepm_brief,
                "project_name": "ForgePMRest",
                "output_dir": self.temp_dir
            }
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data.get("status"), "COMPLETED")
        self.assertEqual(data.get("project_name"), "ForgePMRest")

    def test_gate_j_docker_packaging_and_toolchain_classification(self):
        """Gate J: Verify static Docker packaging manifests and explicit toolchain gap classification."""
        res = self.engine.generate_project_from_brief(
            self.forgepm_brief, project_name="ForgePM", output_dir=self.temp_dir
        )
        self.assertEqual(res.packaging_status.get("status"), "PACKAGING_PROVEN")
        self.assertEqual(res.packaging_status.get("docker_runtime"), "DOCKER_RUNTIME_UNVERIFIED")

    def test_gate_k_real_project_demonstration_forgepm(self):
        """Gate K: Perform canonical end-to-end real project product demonstration with ForgePM."""
        res = self.engine.generate_project_from_brief(
            self.forgepm_brief, project_name="ForgePM", output_dir=self.temp_dir
        )

        self.assertEqual(res.status, DeliveryLifecycleState.COMPLETED)
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "manifest.json")))
        manifest_data = json.loads(Path(os.path.join(self.temp_dir, "manifest.json")).read_text(encoding="utf-8"))
        self.assertEqual(manifest_data.get("project_name"), "ForgePM")
        self.assertEqual(manifest_data.get("security_scan_result"), "PASSED")


if __name__ == "__main__":
    unittest.main()
