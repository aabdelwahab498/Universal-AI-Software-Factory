import sys
import unittest
import tempfile
import shutil
from pathlib import Path

# Add factory-cli and workspace root to path
workspace_dir = Path(__file__).resolve().parent.parent
cli_dir = workspace_dir / "factory-cli"

if str(cli_dir) not in sys.path:
    sys.path.insert(0, str(cli_dir))
if str(workspace_dir) not in sys.path:
    sys.path.insert(0, str(workspace_dir))

from engine.factory_context import FactoryContext
from engine.command_runner import CommandRunner
from engine.agent_router import AgentRouter
from registry.registry_manager import RegistryManager
from registry.project_model import ProjectModel

class TestFactoryCLI(unittest.TestCase):
    def setUp(self):
        self.workspace_dir = workspace_dir
        self.temp_dir = tempfile.mkdtemp()
        self.temp_workspace = Path(self.temp_dir)

        # Mirror factory structure in temp workspace
        (self.temp_workspace / "factory-cli" / "config").mkdir(parents=True)
        (self.temp_workspace / "agents" / "frontend-agent").mkdir(parents=True)
        (self.temp_workspace / "agents" / "backend-agent").mkdir(parents=True)
        (self.temp_workspace / "factory-core" / "workflows").mkdir(parents=True)
        (self.temp_workspace / "projects" / "_template").mkdir(parents=True)

        # Copy factory.yaml template
        shutil.copy2(
            self.workspace_dir / "factory-cli" / "config" / "factory.yaml",
            self.temp_workspace / "factory-cli" / "config" / "factory.yaml"
        )

        # Create dummy template file
        (self.temp_workspace / "projects" / "_template" / "PROJECT_CONTEXT.md").write_text("# Template", encoding="utf-8")

        self.runner = CommandRunner(self.temp_workspace)

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_factory_context(self):
        context = FactoryContext(self.temp_workspace)
        self.assertEqual(context.version, "0.1.0")
        agents = context.get_registered_agents()
        self.assertIn("frontend-agent", agents)
        self.assertIn("backend-agent", agents)

    def test_registry_manager_crud(self):
        reg_file = self.temp_workspace / "projects" / "registry.json"
        mgr = RegistryManager(reg_file)

        # Register
        proj = mgr.register_project("unit-test-app", "projects/unit-test-app", stack=["React", "ASP.NET Core"], agents=["frontend-agent", "backend-agent"])
        self.assertEqual(proj.name, "unit-test-app")
        self.assertEqual(proj.status, "active")

        # List
        projects = mgr.list_projects()
        self.assertEqual(len(projects), 1)
        self.assertEqual(projects[0].name, "unit-test-app")

        # Get
        retrieved = mgr.get_project("unit-test-app")
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.path, "projects/unit-test-app")

        # Update
        updated = mgr.update_project("unit-test-app", version="0.2.0", status="in-review")
        self.assertIsNotNone(updated)
        self.assertEqual(updated.version, "0.2.0")
        self.assertEqual(updated.status, "in-review")

        # Remove
        removed = mgr.remove_project("unit-test-app")
        self.assertTrue(removed)
        self.assertEqual(len(mgr.list_projects()), 0)

    def test_agent_router(self):
        agents = AgentRouter.route_stack(["React", "FastAPI", "SQL"])
        self.assertIn("frontend-agent", agents)
        self.assertIn("ai-agent", agents)
        self.assertIn("database-agent", agents)

        auth_agents = AgentRouter.route_task("implement user authentication and OAuth")
        self.assertIn("security-agent", auth_agents)

    def test_onboard_command(self):
        res = self.runner.onboard_project("sample-service")
        self.assertEqual(res["status"], "success")
        self.assertEqual(res["project_name"], "sample-service")

        target_path = Path(res["path"])
        self.assertTrue((target_path / "PROJECT_CONTEXT.md").exists())
        self.assertTrue((target_path / "ARCHITECTURE.md").exists())

    def test_analyze_command(self):
        proj_res = self.runner.onboard_project("sample-service")
        target_path = Path(proj_res["path"])
        (target_path / "App.tsx").write_text("// React component", encoding="utf-8")
        (target_path / "Service.cs").write_text("// C# Service", encoding="utf-8")

        res = self.runner.analyze_project(str(target_path))
        self.assertEqual(res["status"], "success")
        self.assertTrue(res["detected_stack"]["Frontend"])
        self.assertTrue(res["detected_stack"]["Backend"])
        self.assertTrue(Path(res["report_file"]).exists())

    def test_create_feature_command(self):
        res = self.runner.create_feature("payment-gateway", "sample-service")
        self.assertEqual(res["status"], "success")
        self.assertTrue(Path(res["plan_file"]).exists())

    def test_security_and_release_commands(self):
        sec_res = self.runner.run_security_audit("sample-service")
        self.assertEqual(sec_res["status"], "success")
        self.assertEqual(sec_res["verdict"], "PASS")

        rel_res = self.runner.run_release("sample-service")
        self.assertEqual(rel_res["status"], "success")
        self.assertEqual(rel_res["verdict"], "CLEARED")

if __name__ == "__main__":
    unittest.main()
