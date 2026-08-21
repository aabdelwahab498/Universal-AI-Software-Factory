"""
Tests for Enterprise DevOps & Delivery Platform v0.16.0.
Validates Git operations, pull requests, AI code reviews, CI/CD pipelines, Docker, Kubernetes,
Terraform IaC, multi-cloud deployments, monitoring, SLA, backup, and disaster recovery.
"""

import unittest
import tempfile
import shutil
from pathlib import Path
import sys

# Ensure workspace root and factory-devops are in sys.path
workspace_dir = Path(__file__).resolve().parent.parent
devops_dir = workspace_dir / "factory-devops"
runtime_dir = workspace_dir / "factory-runtime"

for p in [str(workspace_dir), str(devops_dir), str(runtime_dir)]:
    if p not in sys.path:
        sys.path.insert(0, p)

try:
    from factory_devops.devops_engine import DevOpsEngine
    from factory_devops.environment_manager import DeploymentEnvironment
    from factory_devops.deployment_manager import DeploymentStrategy
    from factory_devops.cloud_manager import CloudProvider
    from factory_devops.incident_manager import IncidentSeverity
    from factory_devops.stage_manager import PipelineStage
except ImportError:
    from devops_engine import DevOpsEngine
    from environment_manager import DeploymentEnvironment
    from deployment_manager import DeploymentStrategy
    from cloud_manager import CloudProvider
    from incident_manager import IncidentSeverity
    from stage_manager import PipelineStage


class TestDevOpsEngine(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.temp_workspace = Path(self.temp_dir)
        self.engine = DevOpsEngine()

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    # ------------------------------------------------------------------
    # 1. Repository & Git Management
    # ------------------------------------------------------------------
    def test_repository_and_git_operations(self):
        repo = self.engine.repository_manager.register_repository("my_app")
        self.assertEqual(repo["name"], "my_app")

        commit = self.engine.git_manager.commit("Initial commit", files=["app.py"])
        self.assertIsNotNone(commit["commit_hash"])

        tag = self.engine.git_manager.create_tag("v1.0.0")
        self.assertEqual(tag["tag_name"], "v1.0.0")

        self.assertTrue(self.engine.branch_manager.is_protected("main"))
        self.engine.branch_manager.create_branch("feature/auth")
        self.assertEqual(self.engine.branch_manager.active_branch, "feature/auth")

    # ------------------------------------------------------------------
    # 2. Pull Request & AI Code Review
    # ------------------------------------------------------------------
    def test_pull_request_and_code_review(self):
        pr = self.engine.pull_request_manager.create_pull_request(
            title="Add auth feature",
            description="Adds JWT authentication",
            source_branch="feature/auth",
            target_branch="main"
        )
        self.assertEqual(pr.status.value, "OPEN")

        review = self.engine.code_review_manager.review_code("def login(): pass")
        self.assertTrue(review["passed"])

        self.assertTrue(self.engine.pull_request_manager.approve_pull_request(pr.pr_id, "reviewer1"))
        merged = self.engine.pull_request_manager.merge_pull_request(pr.pr_id)
        self.assertEqual(merged["status"], "MERGED")

    # ------------------------------------------------------------------
    # 3. CI/CD Pipelines & Stage Management
    # ------------------------------------------------------------------
    def test_pipeline_execution_and_stages(self):
        stages = self.engine.stage_manager.get_default_stage_sequence()
        self.assertIn("BUILD", stages)
        self.assertIn("DEPLOY_PROD", stages)

        pipeline_run = self.engine.pipeline_executor.execute_pipeline("test_pipeline", stages[:3])
        self.assertEqual(pipeline_run["status"], "SUCCESS")
        self.assertEqual(len(pipeline_run["stages_executed"]), 3)

    # ------------------------------------------------------------------
    # 4. Artifact & Package Registries
    # ------------------------------------------------------------------
    def test_artifact_and_package_registries(self):
        art = self.engine.artifact_registry.publish_artifact("backend", "1.0.0", b"binary content")
        self.assertEqual(art["status"], "PUBLISHED")
        self.assertIsNotNone(art["checksum"])

        pkg = self.engine.package_registry.push_package("my-app-image", "v1.0.0", "docker")
        self.assertEqual(pkg["status"], "PUSHED")

    # ------------------------------------------------------------------
    # 5. IaC: Docker, Kubernetes & Terraform
    # ------------------------------------------------------------------
    def test_container_and_iac_managers(self):
        # Docker
        df = self.engine.docker_manager.generate_dockerfile(base_image="python:3.11")
        self.assertIn("FROM python:3.11", df)

        img = self.engine.docker_manager.build_image("demo_app", "v1")
        self.assertEqual(img["status"], "BUILT")

        # Kubernetes
        k8s_dep = self.engine.kubernetes_manager.generate_deployment_manifest("demo_app", "demo_app:v1")
        self.assertEqual(k8s_dep["kind"], "Deployment")
        applied = self.engine.kubernetes_manager.apply_manifest(k8s_dep)
        self.assertEqual(applied["status"], "APPLIED")

        # Terraform
        hcl = self.engine.terraform_manager.generate_hcl("aws_s3_bucket", "my_bucket", {"bucket": "my-app-bucket"})
        self.assertIn('resource "aws_s3_bucket" "my_bucket"', hcl)
        plan_res = self.engine.terraform_manager.plan(hcl)
        self.assertEqual(plan_res["status"], "PLAN_SUCCESS")

    # ------------------------------------------------------------------
    # 6. Multi-Cloud & Environments
    # ------------------------------------------------------------------
    def test_cloud_and_environments(self):
        cloud_res = self.engine.cloud_manager.deploy_cloud_instance(CloudProvider.AWS, "t3.medium")
        self.assertEqual(cloud_res["status"], "RUNNING")

        env_cfg = self.engine.environment_manager.get_environment_config(DeploymentEnvironment.PRODUCTION)
        self.assertEqual(env_cfg["name"], "Production")

        dep = self.engine.deployment_manager.deploy(
            app_name="web_service",
            version="1.0.0",
            environment=DeploymentEnvironment.PRODUCTION,
            strategy=DeploymentStrategy.CANARY
        )
        self.assertEqual(dep["status"], "SUCCESS")

    # ------------------------------------------------------------------
    # 7. Release & Rollback
    # ------------------------------------------------------------------
    def test_release_and_rollback(self):
        rel = self.engine.release_pipeline.create_release("web_service", "1.0.0", "Initial release")
        self.assertEqual(rel["status"], "RELEASED")

        rb = self.engine.rollback_manager.trigger_rollback("web_service", DeploymentEnvironment.PRODUCTION, "0.9.9")
        self.assertEqual(rb["status"], "ROLLED_BACK")

    # ------------------------------------------------------------------
    # 8. Monitoring, SLA & Incident Response
    # ------------------------------------------------------------------
    def test_monitoring_sla_incidents(self):
        prom_metrics = self.engine.monitoring_manager.export_prometheus_metrics()
        self.assertIn("http_requests_total", prom_metrics)

        availability = self.engine.sla_manager.calculate_availability()
        self.assertGreater(availability, 99.0)

        error_budget = self.engine.sla_manager.get_error_budget()
        self.assertIn("remaining_error_budget_minutes", error_budget)

        inc = self.engine.incident_manager.raise_incident(
            title="High Latency",
            description="P99 latency exceeding 500ms",
            severity=IncidentSeverity.P2_HIGH
        )
        self.assertEqual(inc["status"], "TRIGGERED")

        resolved = self.engine.incident_manager.resolve_incident(inc["incident_id"], "Autoscaled pods")
        self.assertEqual(resolved["status"], "RESOLVED")

    # ------------------------------------------------------------------
    # 9. Backup & Disaster Recovery
    # ------------------------------------------------------------------
    def test_backup_and_disaster_recovery(self):
        bk = self.engine.backup_manager.create_backup("db_main")
        self.assertEqual(bk["status"], "COMPLETED")

        dr_res = self.engine.disaster_recovery.execute_dr_failover("us-west-2")
        self.assertEqual(dr_res["status"], "FAILOVER_COMPLETED")
        self.assertTrue(dr_res["within_targets"])

    # ------------------------------------------------------------------
    # 10. End-to-End DevOps Engine Workflow
    # ------------------------------------------------------------------
    def test_full_devops_engine_execution(self):
        res = self.engine.run_full_cicd_pipeline("enterprise_app", "v1.0.0")
        self.assertEqual(res["status"], "SUCCESS")
        sdlc = self.engine.get_sdlc_status()
        self.assertIn("status", sdlc)


if __name__ == "__main__":
    unittest.main()
