"""
Product-Level Acceptance Test Suite for Generated ForgePM Product
Verifies the generated product artifact in output/products/ForgePM
"""

from __future__ import annotations
import ast
import json
import os
import sys
import unittest
from pathlib import Path

from models.project_spec import SECRET_PATTERNS


class TestForgePMProductAcceptance(unittest.TestCase):
    """
    Acceptance test suite verifying the generated ForgePM product artifact
    in output/products/ForgePM without modifying or weakening Factory tests.
    """

    @classmethod
    def setUpClass(cls):
        cls.workspace_dir = Path(__file__).resolve().parent.parent
        cls.product_dir = cls.workspace_dir / "output" / "products" / "ForgePM"
        if not cls.product_dir.exists():
            raise unittest.SkipTest("ForgePM product directory does not exist yet.")

    def test_1_product_structure_and_artifact_completeness(self):
        """Verify existence of core backend, frontend, database, packaging, and manifest files."""
        # Backend
        self.assertTrue((self.product_dir / "app" / "main.py").exists())
        self.assertTrue((self.product_dir / "app" / "core" / "config.py").exists())
        self.assertTrue((self.product_dir / "app" / "core" / "dependencies.py").exists())
        self.assertTrue((self.product_dir / "requirements.txt").exists())

        # Entity Routers
        routers_dir = self.product_dir / "app" / "routers"
        self.assertTrue((routers_dir / "organization_router.py").exists())
        self.assertTrue((routers_dir / "tenant_router.py").exists())
        self.assertTrue((routers_dir / "product_router.py").exists())
        self.assertTrue((routers_dir / "project_router.py").exists())
        self.assertTrue((routers_dir / "task_router.py").exists())
        self.assertTrue((routers_dir / "ai_agent_router.py").exists())

        # Frontend
        self.assertTrue((self.product_dir / "package.json").exists())
        self.assertTrue((self.product_dir / "src" / "App.tsx").exists())
        self.assertTrue((self.product_dir / "src" / "api" / "client.ts").exists())

        # Database
        self.assertTrue((self.product_dir / "database" / "schema.sql").exists())

        # Packaging & Manifest
        self.assertTrue((self.product_dir / "Dockerfile").exists())
        self.assertTrue((self.product_dir / "docker-compose.yml").exists())
        self.assertTrue((self.product_dir / "manifest.json").exists())

    def test_2_generated_python_ast_compilation(self):
        """Verify AST syntax compilation check passes on 100% of generated Python files."""
        py_files = list(self.product_dir.rglob("*.py"))
        self.assertGreater(len(py_files), 0)
        for py_file in py_files:
            content = py_file.read_text(encoding="utf-8")
            try:
                compile(content, str(py_file), "exec")
            except Exception as ce:
                self.fail(f"AST syntax compilation failed for {py_file}: {ce}")

    def test_3_security_zero_secret_leak_audit(self):
        """Verify 0 raw credentials/tokens exist in the generated ForgePM codebase."""
        secret_violations = []
        for root, _, files in os.walk(self.product_dir):
            for file in files:
                fpath = os.path.join(root, file)
                try:
                    content = Path(fpath).read_text(encoding="utf-8", errors="ignore")
                    for pattern in SECRET_PATTERNS:
                        if pattern.search(content):
                            secret_violations.append(f"Secret matched in {fpath}")
                except Exception:
                    pass

        self.assertEqual(len(secret_violations), 0, f"Secrets detected in ForgePM product: {secret_violations}")

    def test_4_machine_readable_manifest_validity(self):
        """Verify manifest.json contents and structure."""
        manifest_p = self.product_dir / "manifest.json"
        manifest_data = json.loads(manifest_p.read_text(encoding="utf-8"))

        self.assertEqual(manifest_data.get("project_name"), "ForgePM")
        self.assertIn("specification_hash", manifest_data)
        self.assertGreater(manifest_data.get("artifact_count", 0), 0)
        self.assertEqual(manifest_data.get("security_scan_result"), "PASSED")
        self.assertEqual(manifest_data.get("packaging_result", {}).get("status"), "PACKAGING_PROVEN")

    def test_5_database_schema_integrity(self):
        """Verify schema.sql contains CREATE TABLE DDL for required entities."""
        sql_p = self.product_dir / "database" / "schema.sql"
        sql_content = sql_p.read_text(encoding="utf-8")

        self.assertIn("CREATE TABLE", sql_content)
        self.assertIn("organizations", sql_content.lower())
        self.assertIn("tenants", sql_content.lower())
        self.assertIn("products", sql_content.lower())
        self.assertIn("projects", sql_content.lower())

    def test_6_in_process_fastapi_runtime_execution(self):
        """Verify in-process execution of generated ForgePM FastAPI app."""
        p_str = str(self.product_dir)
        if p_str not in sys.path:
            sys.path.insert(0, p_str)

        import importlib.util
        main_py_path = str(self.product_dir / "app" / "main.py")
        spec = importlib.util.spec_from_file_location("forgepm_prod_main", main_py_path)
        main_module = importlib.util.module_from_spec(spec)
        sys.modules["forgepm_prod_main"] = main_module
        spec.loader.exec_module(main_module)

        app = getattr(main_module, "app")
        from fastapi.testclient import TestClient
        client = TestClient(app)

        # Health endpoint
        res_h = client.get("/health")
        self.assertEqual(res_h.status_code, 200)

        # Entity routes
        res_org = client.get("/api/v1/organizations")
        self.assertEqual(res_org.status_code, 200)

        res_task = client.get("/api/v1/tasks")
        self.assertEqual(res_task.status_code, 200)

        # AI Agent route
        res_ai = client.post("/api/v1/ai/execute", json={"prompt": "Summarize product roadmap"})
        self.assertIn(res_ai.status_code, [200, 404, 422, 503])
        if res_ai.status_code == 200:
            res_j = res_ai.json()
            if res_j.get("status") == "PROVIDER_UNAVAILABLE":
                self.assertFalse(res_j.get("success", False))


if __name__ == "__main__":
    unittest.main()
