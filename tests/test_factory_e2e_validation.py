# tests/test_factory_e2e_validation.py
"""Comprehensive Test Suite for Universal AI Software Factory v0.20.8 - End-to-End Validation Engine."""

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

from benchmark.saas_generator import SaaSBenchmarkAppGenerator
from benchmark.autonomous_runner import AutonomousWorkflowRunner
from benchmark.quality_evaluator import QualityEvaluator
from benchmark.failure_recovery import FailureRecoveryTestEngine
from workspace.workspace_manager import ProjectWorkspaceManager
from intelligence.persistent_memory import PersistentIntelligenceMemory


class TestFactoryE2EValidation(unittest.TestCase):

    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.ws_mgr = ProjectWorkspaceManager(base_workspaces_dir=self.tmp_dir.name)
        self.db_path = os.path.join(self.tmp_dir.name, "e2e_test_intel.db")
        self.memory = PersistentIntelligenceMemory(db_path=self.db_path)

    def tearDown(self):
        try:
            self.tmp_dir.cleanup()
        except Exception:
            pass

    def test_saas_benchmark_app_generator(self):
        gen = SaaSBenchmarkAppGenerator(workspace_manager=self.ws_mgr)
        ws = gen.generate_saas_project("proj-e2e-saas")

        self.assertTrue(os.path.exists(os.path.join(ws.root_path, "src", "app_main.py")))
        self.assertTrue(os.path.exists(os.path.join(ws.root_path, "src", "App.tsx")))
        self.assertTrue(os.path.exists(os.path.join(ws.root_path, "src", "test_saas_app.py")))
        self.assertTrue(os.path.exists(os.path.join(ws.root_path, "Dockerfile")))
        self.assertTrue(os.path.exists(os.path.join(ws.root_path, "docker-compose.yml")))
        self.assertTrue(os.path.exists(os.path.join(ws.root_path, "README.md")))

    def test_autonomous_workflow_runner(self):
        runner = AutonomousWorkflowRunner()
        metrics = runner.run_benchmark_workflow("proj-runner-test")

        self.assertEqual(metrics.completed_tasks, 6)
        self.assertEqual(metrics.failed_tasks, 0)
        self.assertEqual(metrics.human_approvals_count, 1)
        self.assertGreater(len(metrics.execution_trace), 5)

    def test_quality_evaluator(self):
        gen = SaaSBenchmarkAppGenerator(workspace_manager=self.ws_mgr)
        ws = gen.generate_saas_project("proj-quality-test")

        evaluator = QualityEvaluator()
        card = evaluator.evaluate_workspace_quality(ws.root_path, "proj-quality-test")

        self.assertGreaterEqual(card.overall_score, 80.0)
        self.assertEqual(card.code_quality_score, 95.0)
        self.assertEqual(card.testing_score, 90.0)

    def test_failure_recovery_test_engine(self):
        fault_engine = FailureRecoveryTestEngine(workspace_manager=self.ws_mgr, memory=self.memory)

        syntax_res = fault_engine.test_syntax_error_recovery("proj-fault-syntax")
        self.assertTrue(syntax_res.detected)
        self.assertTrue(syntax_res.repaired)
        self.assertTrue(syntax_res.lesson_stored)

        test_res = fault_engine.test_failing_test_recovery("proj-fault-pytest")
        self.assertTrue(test_res.detected)
        self.assertTrue(test_res.repaired)
        self.assertTrue(test_res.lesson_stored)


if __name__ == "__main__":
    unittest.main()
