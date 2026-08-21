"""
Test Suite for Step 4.5.1 Production Packaging & Deployment Manifests.
Validates Dockerfile, docker-compose.yml, entrypoint resolution, healthcheck,
secret isolation, and mock/live mode execution invariants.
"""

from __future__ import annotations
import os
import sys
import unittest
from pathlib import Path

workspace_dir = Path(__file__).resolve().parent.parent
runtime_dir = workspace_dir / "factory-runtime"
gen_dir = workspace_dir / "factory-generation"

for p in [str(runtime_dir), str(gen_dir), str(workspace_dir)]:
    if p not in sys.path:
        sys.path.insert(0, p)

from providers.drivers.openai_driver import OpenAIDriver
from providers.drivers.gemini_driver import GeminiDriver
from providers.provider_router import ProviderRouter
from providers.ai_output_validator import AIOutputValidator
from orchestration.ai_governance_pipeline import AIGovernancePipelineEngine
from models.execution import Task, TaskStatus


class TestProductionPackaging(unittest.IsolatedAsyncioTestCase):

    def setUp(self) -> None:
        self.workspace = workspace_dir

    def test_1_dockerfile_existence_and_structure(self):
        dockerfile_path = self.workspace / "Dockerfile"
        self.assertTrue(dockerfile_path.exists(), "Dockerfile must exist at workspace root")

        content = dockerfile_path.read_text(encoding="utf-8")
        self.assertIn("FROM python:3.11-slim", content)
        self.assertIn("ENV PYTHONPATH=", content)
        self.assertIn("EXPOSE 8000", content)
        self.assertIn("HEALTHCHECK", content)
        self.assertIn("uvicorn", content)
        self.assertIn("factoryuser", content)

    def test_2_docker_compose_existence_and_structure(self):
        compose_path = self.workspace / "docker-compose.yml"
        self.assertTrue(compose_path.exists(), "docker-compose.yml must exist at workspace root")

        content = compose_path.read_text(encoding="utf-8")
        self.assertIn("factory-control-plane", content)
        self.assertIn("OPENAI_API_KEY", content)
        self.assertIn("GEMINI_API_KEY", content)
        self.assertIn("healthcheck:", content)

    def test_3_secret_scan_audit_in_deployment_manifests(self):
        manifest_files = [
            self.workspace / "Dockerfile",
            self.workspace / "docker-compose.yml",
            self.workspace / ".dockerignore",
            self.workspace / "requirements.txt"
        ]

        forbidden_patterns = ["sk-proj-", "AIzaSy", "Bearer "]
        for mf in manifest_files:
            if mf.exists():
                text = mf.read_text(encoding="utf-8")
                for pat in forbidden_patterns:
                    self.assertNotIn(pat, text, f"Raw secret pattern '{pat}' found in deployment manifest {mf.name}")

    def test_4_control_plane_entrypoint_and_health_endpoint(self):
        from api.app import health_check
        res = health_check()
        self.assertIsNotNone(res)
        self.assertEqual(res["status"], "healthy")
        self.assertIn("0.21.0", str(res["version"]))

    async def test_5_mock_mode_execution_without_credentials(self):
        pipeline = AIGovernancePipelineEngine()
        task = Task(name="Mock Packaging Task", agent="backend_engineer", payload={"prompt": "Packaging test"})
        sub = pipeline.submit_task(task, approval_required=True)
        pipeline.process_approval_decision(sub["gate_id"], approved=True)

        results = await pipeline.process_all_queued_tasks(mode="mock")
        self.assertEqual(len(results), 1)
        res = results[0]
        self.assertEqual(res["status"], "COMPLETED")
        self.assertEqual(task.status, TaskStatus.COMPLETED)

    async def test_6_live_mode_without_credentials_returns_truthful_unavailable(self):
        # Ensure API keys are cleared for test
        old_openai = os.environ.pop("OPENAI_API_KEY", None)
        old_gemini = os.environ.pop("GEMINI_API_KEY", None)

        try:
            openai_driver = OpenAIDriver()
            res_openai = await openai_driver.chat("Test prompt", mode="live")
            self.assertEqual(res_openai["status"], "PROVIDER_UNAVAILABLE")

            gemini_driver = GeminiDriver()
            res_gemini = await gemini_driver.chat("Test prompt", mode="live")
            self.assertEqual(res_gemini["status"], "PROVIDER_UNAVAILABLE")
        finally:
            if old_openai:
                os.environ["OPENAI_API_KEY"] = old_openai
            if old_gemini:
                os.environ["GEMINI_API_KEY"] = old_gemini

    def test_7_architectural_invariants_safeguard(self):
        router = ProviderRouter()
        self.assertIsNotNone(router)

        validator = AIOutputValidator()
        self.assertIsNotNone(validator)

        # Validate that QualityAuditResult accepted evaluates correctly
        val_res = validator.validate_payload(
            {"status": "SUCCESS", "provider_id": "mock", "model": "gpt-4o", "content": "valid output"},
            task_id="t-1"
        )
        audit_res = validator.validate_to_quality_result(val_res.to_dict())
        self.assertTrue(audit_res.accepted)


if __name__ == "__main__":
    unittest.main()
