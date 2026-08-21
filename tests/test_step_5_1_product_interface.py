"""
Product Interface & Delivery Pipeline Acceptance Test Suite (v0.19.1)
Step 5.1 — Real Product Interface Verification
"""

from __future__ import annotations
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
from api.app import app, generate_project_from_prompt
from models.project_spec import FullStackProjectSpecification, SECRET_PATTERNS


class TestStep51ProductInterface(unittest.TestCase):
    """
    Comprehensive acceptance test suite verifying Step 5.1:
    Canonical Product Entrypoint, REST API (POST /api/v1/projects/generate),
    CLI interface, Product Delivery Engine, Secret Auditing, and Manifest generation.
    """

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp(prefix="factory_step51_test_")
        self.engine = ProductDeliveryEngine()
        self.valid_brief = (
            "Build an enterprise CRM application named EnterpriseCRM with React TypeScript frontend, "
            "Python FastAPI backend, PostgreSQL database, JWT authentication, and Gemini AI assistant."
        )

    def tearDown(self):
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_1_natural_language_brief_accepted(self):
        """Test 1: Natural language brief accepted by ProductDeliveryEngine."""
        res = self.engine.generate_project_from_brief(
            self.valid_brief, project_name="EnterpriseCRM", output_dir=self.temp_dir
        )
        self.assertIsNotNone(res.request_id)
        self.assertTrue(res.request_id.startswith("req-"))

    def test_2_specification_generated(self):
        """Test 2: Specification derived from brief."""
        res = self.engine.generate_project_from_brief(
            self.valid_brief, project_name="EnterpriseCRM", output_dir=self.temp_dir
        )
        self.assertIsNotNone(res.specification)
        self.assertEqual(res.specification.get("project_name"), "EnterpriseCRM")

    def test_3_project_generation_starts_and_completes(self):
        """Test 3: Project generation starts and completes through MasterApplicationFactory."""
        res = self.engine.generate_project_from_brief(
            self.valid_brief, project_name="EnterpriseCRM", output_dir=self.temp_dir
        )
        self.assertEqual(res.status, DeliveryLifecycleState.COMPLETED)

    def test_4_correct_factories_selected(self):
        """Test 4: Correct factories selected based on specification."""
        res = self.engine.generate_project_from_brief(
            self.valid_brief, project_name="EnterpriseCRM", output_dir=self.temp_dir
        )
        self.assertTrue(any("main.py" in p for p in res.written_files))
        self.assertTrue(any("schema.sql" in p for p in res.written_files))
        self.assertTrue(any("App.tsx" in p for p in res.written_files))

    def test_5_artifacts_generated(self):
        """Test 5: Artifact files exist on disk."""
        res = self.engine.generate_project_from_brief(
            self.valid_brief, project_name="EnterpriseCRM", output_dir=self.temp_dir
        )
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "app", "main.py")))
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "src", "App.tsx")))

    def test_6_artifacts_registered(self):
        """Test 6: Generated artifacts registered in delivery result."""
        res = self.engine.generate_project_from_brief(
            self.valid_brief, project_name="EnterpriseCRM", output_dir=self.temp_dir
        )
        self.assertGreater(len(res.artifacts), 0)

    def test_7_security_scan_passes(self):
        """Test 7: Security secret scan passes."""
        res = self.engine.generate_project_from_brief(
            self.valid_brief, project_name="EnterpriseCRM", output_dir=self.temp_dir
        )
        self.assertEqual(res.security_results.get("secret_scan"), "PASSED")

    def test_8_artifact_manifest_generated(self):
        """Test 8: Machine-readable manifest.json generated."""
        res = self.engine.generate_project_from_brief(
            self.valid_brief, project_name="EnterpriseCRM", output_dir=self.temp_dir
        )
        manifest_p = os.path.join(self.temp_dir, "manifest.json")
        self.assertTrue(os.path.exists(manifest_p))
        manifest_data = json.loads(Path(manifest_p).read_text(encoding="utf-8"))
        self.assertIn("specification_hash", manifest_data)
        self.assertEqual(manifest_data.get("security_scan_result"), "PASSED")

    def test_9_packaging_manifests_generated(self):
        """Test 9: Dockerfile and docker-compose.yml generated."""
        res = self.engine.generate_project_from_brief(
            self.valid_brief, project_name="EnterpriseCRM", output_dir=self.temp_dir
        )
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "Dockerfile")))
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "docker-compose.yml")))

    def test_10_final_result_completed(self):
        """Test 10: Lifecycle status is COMPLETED when all internal gates pass."""
        res = self.engine.generate_project_from_brief(
            self.valid_brief, project_name="EnterpriseCRM", output_dir=self.temp_dir
        )
        self.assertEqual(res.status, DeliveryLifecycleState.COMPLETED)

    def test_11_unsupported_technology_rejected_truthfully(self):
        """Test 11: Unsupported technology brief rejected truthfully."""
        bad_brief = "Build an enterprise system using PHP and Laravel with Ruby on Rails."
        res = self.engine.generate_project_from_brief(
            bad_brief, project_name="PhpApp", output_dir=self.temp_dir
        )
        self.assertEqual(res.status, DeliveryLifecycleState.UNSUPPORTED_REQUEST)
        self.assertTrue(any("Unsupported technology" in e for e in res.errors))

    def test_12_invalid_specification_fails_closed(self):
        """Test 12: Incomplete or ambiguous prompt brief fails closed."""
        res = self.engine.generate_project_from_brief(
            "app", project_name="ShortApp", output_dir=self.temp_dir
        )
        self.assertEqual(res.status, DeliveryLifecycleState.SPECIFICATION_INVALID)

    def test_13_secret_containing_input_fails_security(self):
        """Test 13: Input brief containing raw API key fails closed immediately."""
        secret_brief = "Build a web app with API key sk-1234567890abcdef1234567890 for authentication"
        res = self.engine.generate_project_from_brief(
            secret_brief, project_name="SecretApp", output_dir=self.temp_dir
        )
        self.assertEqual(res.status, DeliveryLifecycleState.FAILED)
        self.assertEqual(res.security_results.get("secret_scan"), "FAILED")

    def test_14_provider_unavailable_truthful_behavior(self):
        """Test 14: Provider unavailable status is reported truthfully without fake AI output."""
        res = self.engine.generate_project_from_brief(
            self.valid_brief, project_name="EnterpriseCRM", output_dir=self.temp_dir
        )
        ai_router = Path(os.path.join(self.temp_dir, "app", "routers", "ai_agent_router.py")).read_text(encoding="utf-8")
        self.assertIn("PROVIDER_UNAVAILABLE", ai_router)

    def test_15_rest_api_endpoint_generation(self):
        """Test 15: POST /api/v1/projects/generate REST API endpoint operational via TestClient."""
        from fastapi.testclient import TestClient
        client = TestClient(app)

        res = client.post(
            "/api/v1/projects/generate",
            json={
                "prompt": self.valid_brief,
                "project_name": "RestApiCRM",
                "output_dir": self.temp_dir
            }
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data.get("status"), "COMPLETED")
        self.assertEqual(data.get("project_name"), "RestApiCRM")


if __name__ == "__main__":
    unittest.main()
