# tests/test_factory_hardening.py
"""Comprehensive Test Suite for Universal AI Software Factory v0.20.9 - Production Hardening Engine."""

import sys
import os
import unittest
import tempfile
from pathlib import Path

# Add factory-runtime and workspace root to sys.path
workspace_dir = Path(__file__).resolve().parent.parent
runtime_dir = workspace_dir / "factory-runtime"

if str(runtime_dir) not in sys.path:
    sys.path.insert(0, str(runtime_dir))
if str(workspace_dir) not in sys.path:
    sys.path.insert(0, str(workspace_dir))

from hardening.repo_analyzer import RepositoryAnalyzer
from hardening.code_intelligence import CodeIntelligenceEngine
from hardening.security_hardening import SecurityHardeningEngine
from hardening.cicd_integrator import CICDIntegrator
from hardening.multi_project_benchmark import MultiProjectBenchmarkSuite
from workspace.workspace_manager import ProjectWorkspaceManager


class TestFactoryHardening(unittest.TestCase):

    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.ws_mgr = ProjectWorkspaceManager(base_workspaces_dir=self.tmp_dir.name)

    def tearDown(self):
        try:
            self.tmp_dir.cleanup()
        except Exception:
            pass

    def test_repository_analyzer(self):
        ws = self.ws_mgr.get_or_create_workspace("proj-repo-test")
        ws.fs.create_file("src/app.py", "import fastapi\n")
        ws.fs.create_file("requirements.txt", "fastapi==0.100.0\n")

        analyzer = RepositoryAnalyzer(repo_path=ws.root_path)
        report = analyzer.analyze_repository()

        self.assertIn("Python", report.detected_languages)
        self.assertIn("Fastapi", report.detected_frameworks)
        self.assertGreater(len(report.dependencies), 0)

    def test_code_intelligence_engine(self):
        ws = self.ws_mgr.get_or_create_workspace("proj-code-intel")
        ws.fs.create_file("src/service.py", "def calculate_total(): return 100\n")
        ws.fs.create_file("src/api.py", "from src.service import calculate_total\n")

        ci = CodeIntelligenceEngine(workspace_root=ws.root_path)
        symbols = ci.discover_symbols(ws.fs.read_file("src/service.py"))
        self.assertEqual(len(symbols), 1)
        self.assertEqual(symbols[0].name, "calculate_total")

        impact = ci.analyze_modification_impact("src/service.py", "calculate_total")
        self.assertIn("src/api.py", impact.dependent_files)

    def test_security_hardening_engine(self):
        audit_file = os.path.join(self.tmp_dir.name, "audit.jsonl")
        sec = SecurityHardeningEngine(audit_log_path=audit_file)

        # RBAC Check
        self.assertTrue(sec.authorize_agent_action("backend_engineer", "create_file"))
        self.assertFalse(sec.authorize_agent_action("product_analyst", "execute_terminal"))

        # Secret Masking
        raw_text = "database_password = 'admin_secret_123456'"
        masked = sec.mask_secrets(raw_text)
        self.assertIn("[REDACTED_SECRET]", masked)

        # Audit Logging
        entry = sec.log_audit_event("agent-1", "backend_engineer", "create_file", "src/main.py", "ALLOWED", raw_text)
        self.assertEqual(entry.status, "ALLOWED")

    def test_cicd_integrator(self):
        integrator = CICDIntegrator(workspace_manager=self.ws_mgr)
        manifests = integrator.generate_pipeline_manifests("proj-cicd-test", "Mishkat CI")

        self.assertTrue(os.path.exists(manifests.github_workflow_path))
        self.assertTrue(os.path.exists(manifests.gitlab_ci_path))
        self.assertTrue(os.path.exists(manifests.dockerfile_path))
        self.assertTrue(os.path.exists(manifests.docker_compose_path))
        self.assertTrue(os.path.exists(manifests.deploy_script_path))

    def test_multi_project_benchmark_suite(self):
        suite = MultiProjectBenchmarkSuite(workspace_manager=self.ws_mgr)

        crud_res = suite.run_crud_benchmark("bench-crud-test")
        self.assertTrue(crud_res.generation_success)

        saas_res = suite.run_saas_benchmark("bench-saas-test")
        self.assertTrue(saas_res.generation_success)

        ent_res = suite.run_enterprise_benchmark("bench-ent-test")
        self.assertTrue(ent_res.generation_success)


if __name__ == "__main__":
    unittest.main()
