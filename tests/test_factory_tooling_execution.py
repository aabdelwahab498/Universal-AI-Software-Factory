# tests/test_factory_tooling_execution.py
"""Comprehensive Test Suite for Universal AI Software Factory v0.20.7 - Agent Tooling & Execution Environment."""

import sys
import os
import unittest
import tempfile
import shutil
from pathlib import Path

# Add factory-runtime and workspace root to sys.path
workspace_dir = Path(__file__).resolve().parent.parent
runtime_dir = workspace_dir / "factory-runtime"

if str(runtime_dir) not in sys.path:
    sys.path.insert(0, str(runtime_dir))
if str(workspace_dir) not in sys.path:
    sys.path.insert(0, str(workspace_dir))

from tools.fs_tool import FileSystemTool
from tools.git_tool import GitTool
from tools.terminal_tool import TerminalTool
from workspace.workspace_manager import ProjectWorkspaceManager
from sandbox.sandbox_engine import ExecutionSandbox, SandboxConfig
from validation.validator import CodeValidator
from artifacts.artifact_tracker import ArtifactTracker
from pipeline.code_pipeline import CodeGenerationPipeline
from intelligence.persistent_memory import PersistentIntelligenceMemory


class TestFactoryToolingExecution(unittest.TestCase):

    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.ws_mgr = ProjectWorkspaceManager(base_workspaces_dir=self.tmp_dir.name)
        self.db_path = os.path.join(self.tmp_dir.name, "intel_test.db")
        self.memory = PersistentIntelligenceMemory(db_path=self.db_path)

    def tearDown(self):
        try:
            self.tmp_dir.cleanup()
        except Exception:
            pass

    def test_file_system_tool(self):
        fs = FileSystemTool(root_dir=self.tmp_dir.name)
        fpath = fs.create_file("test.txt", "Hello World")
        self.assertTrue(os.path.exists(fpath))
        self.assertEqual(fs.read_file("test.txt"), "Hello World")

        fs.modify_file("test.txt", "Updated Content")
        self.assertEqual(fs.read_file("test.txt"), "Updated Content")

        files = fs.search_files("*.txt")
        self.assertIn("test.txt", files)

        self.assertTrue(fs.delete_file("test.txt"))
        self.assertFalse(os.path.exists(fpath))

    def test_git_tool(self):
        git = GitTool(repo_dir=self.tmp_dir.name)
        init_res = git.init_repository()
        self.assertIsNotNone(init_res)

        fs = FileSystemTool(root_dir=self.tmp_dir.name)
        fs.create_file("dummy.txt", "content")
        commit_res = git.commit_changes("Initial commit")
        self.assertIsNotNone(commit_res)

        history = git.inspect_history(limit=2)
        self.assertGreater(len(history), 0)

    def test_terminal_tool(self):
        term = TerminalTool(cwd=self.tmp_dir.name)
        res = term.execute_command("echo 'Hello Terminal'")
        self.assertEqual(res.exit_code, 0)
        self.assertIn("Hello Terminal", res.stdout)

    def test_workspace_manager(self):
        ws = self.ws_mgr.get_or_create_workspace("proj-200")
        self.assertTrue(os.path.exists(ws.src_path))
        self.assertTrue(os.path.exists(ws.artifacts_path))
        self.assertTrue(os.path.exists(ws.logs_path))
        self.assertTrue(os.path.exists(ws.history_path))

    def test_workspace_git_isolation_boundary(self):
        """Verify generated workspaces are independent Git repos and never tracked as gitlinks by parent."""
        import subprocess
        ws_name = "proj-runner-isolation-test"
        ws = self.ws_mgr.get_or_create_workspace(ws_name)
        try:
            ws.git.init_repository()
            ws.fs.create_file("src/main.py", "print('hello')\n")
            ws.git.commit_changes("Initial commit")

            # 1. Independent .git exists
            self.assertTrue(os.path.exists(Path(ws.root_path) / ".git"))

            # 2. Parent repository Git index does NOT track workspace
            res = subprocess.run(
                ["git", "ls-files", "-s", "factory-engineering/data/workspaces"],
                cwd=str(workspace_dir),
                capture_output=True,
                text=True
            )
            self.assertEqual(res.stdout.strip(), "")

            # 3. .gitmodules does NOT exist
            self.assertFalse(os.path.exists(workspace_dir / ".gitmodules"))
        finally:
            shutil.rmtree(ws.root_path, ignore_errors=True)

    def test_execution_sandbox_security(self):
        sandbox = ExecutionSandbox(workspace_root=self.tmp_dir.name)
        blocked_res = sandbox.run_isolated_command("rm -rf /")
        self.assertEqual(blocked_res.exit_code, 126)
        self.assertIn("Security Policy Denied", blocked_res.stderr)

        safe_res = sandbox.run_isolated_command("echo 'Safe Sandbox'")
        self.assertEqual(safe_res.exit_code, 0)
        self.assertTrue(safe_res.is_sandboxed)

    def test_code_validator(self):
        validator = CodeValidator(memory=self.memory)
        valid_code = "def foo(): return 42\n"
        invalid_code = "def foo(): return (\n"

        self.assertEqual(len(validator.validate_code_file("good.py", valid_code)), 0)
        self.assertGreater(len(validator.validate_code_file("bad.py", invalid_code)), 0)

    def test_artifact_tracker(self):
        art_dir = os.path.join(self.tmp_dir.name, "artifacts")
        tracker = ArtifactTracker(artifacts_dir=art_dir)
        art = tracker.register_artifact("proj-200", "main.py", "print('hello')", "CODE")

        self.assertEqual(art.version, 1)
        self.assertEqual(art.relative_path, "main.py")

        artifacts = tracker.get_artifacts_for_project("proj-200")
        self.assertEqual(len(artifacts), 1)

    def test_code_generation_pipeline(self):
        pipeline = CodeGenerationPipeline(workspace_manager=self.ws_mgr)
        res = pipeline.execute_project_pipeline(
            project_id="proj-pipeline-test",
            project_name="Mishkat Engine",
            requirement="Create a main application runner with unit tests"
        )
        self.assertEqual(res.project_id, "proj-pipeline-test")
        self.assertTrue(res.validation_report.is_valid)
        self.assertGreater(len(res.generated_files), 2)


if __name__ == "__main__":
    unittest.main()
