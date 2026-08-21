"""
Real Project Generation Acceptance Test Suite (v0.19.1)
Step 5.0 — Real Project Operational Acceptance (ForgePM)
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


class TestRealProjectGenerationAcceptance(unittest.TestCase):
    """
    Operational Acceptance test suite for Step 5.0:
    Natural-language brief -> PromptIntentTranslator -> Specification -> FullStackOrchestrator
    -> Real Product Artifacts (ForgePM) -> QA & AST Verification -> In-Process Runtime -> Packaging.
    """

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp(prefix="forgepm_acceptance_")
        self.project_intelligence = ProjectIntelligence()
        self.master_factory = MasterApplicationFactory()
        self.canonical_brief = (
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

    def test_1_natural_language_brief_translation(self):
        """Phase C: Verify real natural language brief translation into a validated specification."""
        intent_res = self.project_intelligence.create_spec_from_brief(
            self.canonical_brief, project_name="ForgePM"
        )
        self.assertTrue(intent_res.is_valid)
        spec = intent_res.spec

        # Validate spec schema
        spec.validate()
        self.assertEqual(spec.project_name, "ForgePM")

        # Verify technology choices derived from prompt
        self.assertEqual(spec.backend.language, "python")
        self.assertEqual(spec.backend.framework, "fastapi")
        self.assertEqual(spec.database.engine, "postgresql")
        self.assertTrue(spec.auth.enabled)
        self.assertEqual(spec.auth.type, "jwt")
        self.assertTrue(spec.ai.enabled)
        self.assertEqual(spec.ai.provider, "gemini")

        # Verify domain entities extracted from prompt brief
        entity_names = {e.entity_name for e in spec.domain.entities}
        self.assertIn("Organization", entity_names)
        self.assertIn("Tenant", entity_names)
        self.assertIn("Product", entity_names)
        self.assertIn("Project", entity_names)
        self.assertIn("Task", entity_names)

        # Verify intent classification
        classification = intent_res.classification
        self.assertIn("Backend: Python FastAPI", classification.required)
        self.assertIn("Database: PostgreSQL", classification.required)
        self.assertIn("Authentication (JWT)", classification.required)

    def test_2_real_factory_execution_pipeline(self):
        """Phase D: Run the natural-language brief through the actual end-to-end Factory pipeline."""
        intent_res = self.project_intelligence.create_spec_from_brief(
            self.canonical_brief, project_name="ForgePM"
        )
        spec = intent_res.spec

        result = self.master_factory.generate_application(spec, output_dir=self.temp_dir)

        self.assertEqual(result.state, ExecutionState.SUCCESS, f"Generation failed: {result.errors}")
        self.assertEqual(len(result.errors), 0)
        self.assertGreater(len(result.written_files), 0)

        # Verify 9 execution steps completed successfully
        self.assertEqual(len(result.plan.steps), 9)
        for step in result.plan.steps:
            self.assertEqual(step.status, StepStatus.SUCCESS)

    def test_3_generated_product_artifact_inventory(self):
        """Phase E: Inspect actual generated files and verify required artifact categories on disk."""
        intent_res = self.project_intelligence.create_spec_from_brief(
            self.canonical_brief, project_name="ForgePM"
        )
        result = self.master_factory.generate_application(intent_res.spec, output_dir=self.temp_dir)

        # 1. Backend Artifacts
        app_dir = os.path.join(self.temp_dir, "app")
        self.assertTrue(os.path.exists(os.path.join(app_dir, "main.py")))
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "requirements.txt")))
        self.assertTrue(os.path.exists(os.path.join(app_dir, "core", "config.py")))
        self.assertTrue(os.path.exists(os.path.join(app_dir, "core", "dependencies.py")))
        self.assertTrue(os.path.exists(os.path.join(app_dir, "routers", "organization_router.py")))
        self.assertTrue(os.path.exists(os.path.join(app_dir, "routers", "product_router.py")))
        self.assertTrue(os.path.exists(os.path.join(app_dir, "routers", "project_router.py")))
        self.assertTrue(os.path.exists(os.path.join(app_dir, "routers", "task_router.py")))
        self.assertTrue(os.path.exists(os.path.join(app_dir, "routers", "ai_agent_router.py")))

        # 2. Frontend Artifacts
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "package.json")))
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "tsconfig.json")))
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "index.html")))
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "src", "main.tsx")))
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "src", "App.tsx")))
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "src", "api", "client.ts")))
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "src", "context", "AuthContext.tsx")))

        # 3. Database Schema Artifacts
        db_sql = os.path.join(self.temp_dir, "database", "schema.sql")
        self.assertTrue(os.path.exists(db_sql))
        sql_content = Path(db_sql).read_text(encoding="utf-8")
        self.assertIn("CREATE TABLE", sql_content)

        # 4. Packaging Artifacts
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "Dockerfile")))
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "docker-compose.yml")))

    def test_4_ast_compilation_and_security_secret_scan(self):
        """Phase F & H: Run Python AST syntax validation and security secret scan across generated codebase."""
        intent_res = self.project_intelligence.create_spec_from_brief(
            self.canonical_brief, project_name="ForgePM"
        )
        result = self.master_factory.generate_application(intent_res.spec, output_dir=self.temp_dir)

        # AST Syntax Check
        py_files = list(Path(self.temp_dir).rglob("*.py"))
        self.assertGreater(len(py_files), 0)
        for py_file in py_files:
            content = py_file.read_text(encoding="utf-8")
            try:
                compile(content, str(py_file), "exec")
            except Exception as ce:
                self.fail(f"AST compilation failed for generated Python file {py_file}: {ce}")

        # Security Secret Audit Scan
        secret_violations = []
        for root, _, files in os.walk(self.temp_dir):
            for file in files:
                filepath = os.path.join(root, file)
                try:
                    content = Path(filepath).read_text(encoding="utf-8", errors="ignore")
                    for pattern in SECRET_PATTERNS:
                        if pattern.search(content):
                            secret_violations.append(f"Secret pattern matched in {filepath}")
                except Exception:
                    pass

        self.assertEqual(len(secret_violations), 0, f"Embedded secrets detected in generated code: {secret_violations}")

    def test_5_in_process_runtime_verification(self):
        """Phase F: Execute generated ForgePM FastAPI endpoints dynamically in-process."""
        intent_res = self.project_intelligence.create_spec_from_brief(
            self.canonical_brief, project_name="ForgePM"
        )
        result = self.master_factory.generate_application(intent_res.spec, output_dir=self.temp_dir)

        if self.temp_dir not in sys.path:
            sys.path.insert(0, self.temp_dir)

        import importlib.util
        main_py_path = os.path.join(self.temp_dir, "app", "main.py")
        spec = importlib.util.spec_from_file_location("forgepm_main", main_py_path)
        main_module = importlib.util.module_from_spec(spec)
        sys.modules["forgepm_main"] = main_module
        spec.loader.exec_module(main_module)

        app = getattr(main_module, "app")
        from fastapi.testclient import TestClient
        client = TestClient(app)

        # 1. Health endpoint
        res_health = client.get("/health")
        self.assertEqual(res_health.status_code, 200)
        health_data = res_health.json()
        self.assertIn(health_data.get("status"), ["HEALTHY", "healthy"])

        # 2. Entity REST routes
        res_org = client.get("/api/v1/organizations")
        self.assertEqual(res_org.status_code, 200)

        res_prod = client.get("/api/v1/products")
        self.assertEqual(res_prod.status_code, 200)

        res_proj = client.get("/api/v1/projects")
        self.assertEqual(res_proj.status_code, 200)

        # 3. AI Agent route
        res_ai = client.post("/api/v1/ai/execute", json={"prompt": "Summarize product backlog"})
        self.assertIn(res_ai.status_code, [200, 404, 422, 503])
        if res_ai.status_code == 200:
            res_json = res_ai.json()
            if res_json.get("status") == "PROVIDER_UNAVAILABLE":
                self.assertFalse(res_json.get("success", False))

    def test_6_packaging_manifest_validation_and_toolchain_evaluation(self):
        """Phase F: Validate Docker packaging manifests statically and evaluate Docker host toolchain."""
        intent_res = self.project_intelligence.create_spec_from_brief(
            self.canonical_brief, project_name="ForgePM"
        )
        result = self.master_factory.generate_application(intent_res.spec, output_dir=self.temp_dir)

        df_path = os.path.join(self.temp_dir, "Dockerfile")
        dc_path = os.path.join(self.temp_dir, "docker-compose.yml")

        self.assertTrue(os.path.exists(df_path))
        self.assertTrue(os.path.exists(dc_path))

        df_content = Path(df_path).read_text(encoding="utf-8")
        self.assertIn("FROM python", df_content)
        self.assertIn("COPY", df_content)
        self.assertIn("CMD", df_content)

        dc_content = Path(dc_path).read_text(encoding="utf-8")
        self.assertIn("version:", dc_content)
        self.assertIn("services:", dc_content)

        # Check Docker daemon availability
        try:
            res = subprocess.run(["docker", "info"], capture_output=True, text=True, timeout=5)
            docker_available = res.returncode == 0
        except Exception:
            docker_available = False

        if not docker_available:
            print("\n[NOTE] Docker Desktop Linux daemon is unavailable on host. Toolchain classified as DOCKER RUNTIME TOOLCHAIN BLOCKED.")


if __name__ == "__main__":
    unittest.main()
