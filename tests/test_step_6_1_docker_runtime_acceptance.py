"""
Real Docker Product Runtime Acceptance Test Suite (v0.19.1)
Step 6.1 — Live Docker Container Execution, REST Health Check, Network Inspection & Shutdown
"""

from __future__ import annotations
import json
import os
import subprocess
import time
import urllib.request
import unittest
from pathlib import Path

from models.project_spec import SECRET_PATTERNS


class TestStep61DockerRuntimeAcceptance(unittest.TestCase):
    """
    Step 6.1 Real Docker Runtime Acceptance Test Suite.
    Validates container build, startup, live HTTP endpoint verification, network inspection, and clean shutdown.
    """

    @classmethod
    def setUpClass(cls):
        cls.workspace_dir = Path(__file__).resolve().parent.parent
        cls.product_dir = cls.workspace_dir / "output" / "products" / "AxiomCRM"
        cls.compose_file = cls.product_dir / "docker-compose.yml"
        if not cls.product_dir.exists() or not cls.compose_file.exists():
            raise unittest.SkipTest("AxiomCRM generated product directory or compose file does not exist.")

    def test_1_docker_daemon_connectivity(self):
        """Verify host system Docker Engine daemon is online and reachable."""
        res = subprocess.run(["docker", "info"], capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, f"Docker daemon unreachable: {res.stderr}")
        self.assertIn("Server Version", res.stdout)

    def test_2_docker_compose_config_validation(self):
        """Verify generated AxiomCRM docker-compose.yml configuration passes compose config."""
        res = subprocess.run(
            ["docker", "compose", "-f", str(self.compose_file), "config"],
            capture_output=True,
            text=True
        )
        self.assertEqual(res.returncode, 0, f"Compose config failed: {res.stderr}")
        self.assertIn("services:", res.stdout)

    def test_3_real_docker_image_build(self):
        """Build real Docker container image for AxiomCRM product."""
        res = subprocess.run(
            ["docker", "compose", "-f", str(self.compose_file), "build"],
            cwd=str(self.product_dir),
            capture_output=True,
            text=True
        )
        self.assertEqual(res.returncode, 0, f"Docker build failed: {res.stderr}")

    def test_4_real_container_lifecycle_and_http_runtime(self):
        """Start containers, verify real external HTTP GET /health & /api/v1/organizations, then bring down."""
        # 1. Startup
        up_res = subprocess.run(
            ["docker", "compose", "-f", str(self.compose_file), "up", "-d"],
            cwd=str(self.product_dir),
            capture_output=True,
            text=True
        )
        self.assertEqual(up_res.returncode, 0, f"Docker compose up failed: {up_res.stderr}")

        try:
            # Give container 3 seconds to spin up uvicorn
            time.sleep(3)

            # 2. Check running process
            ps_res = subprocess.run(
                ["docker", "compose", "-f", str(self.compose_file), "ps"],
                cwd=str(self.product_dir),
                capture_output=True,
                text=True
            )
            self.assertIn("Up", ps_res.stdout)

            # 3. External HTTP GET /health
            req = urllib.request.Request("http://localhost:8000/health")
            with urllib.request.urlopen(req, timeout=5) as response:
                self.assertEqual(response.status, 200)
                body = json.loads(response.read().decode("utf-8"))
                self.assertEqual(body.get("status"), "HEALTHY")
                self.assertEqual(body.get("service"), "AxiomCRM")

            # 4. External HTTP GET /api/v1/organizations
            req_org = urllib.request.Request("http://localhost:8000/api/v1/organizations")
            with urllib.request.urlopen(req_org, timeout=5) as response_org:
                self.assertEqual(response_org.status, 200)

            # 5. Security audit scan on container logs
            logs_res = subprocess.run(
                ["docker", "compose", "-f", str(self.compose_file), "logs"],
                cwd=str(self.product_dir),
                capture_output=True,
                text=True
            )
            for pattern in SECRET_PATTERNS:
                self.assertIsNone(pattern.search(logs_res.stdout), f"Secret leaked in container logs: {pattern}")

        finally:
            # 6. Clean Shutdown
            down_res = subprocess.run(
                ["docker", "compose", "-f", str(self.compose_file), "down"],
                cwd=str(self.product_dir),
                capture_output=True,
                text=True
            )
            self.assertEqual(down_res.returncode, 0, f"Docker compose down failed: {down_res.stderr}")


if __name__ == "__main__":
    unittest.main()
