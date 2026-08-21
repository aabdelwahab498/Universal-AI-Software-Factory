"""
Tests for Factory Workspace & Developer Operating Environment v0.14.0.
Validates Workspace lifecycle, API isolation, dashboard integration, command routing,
panel management, and session restoration.
"""

import unittest
import tempfile
import shutil
from pathlib import Path
import sys

# Ensure workspace root and factory-runtime are in python path
workspace_dir = Path(__file__).resolve().parent.parent
runtime_dir = workspace_dir / "factory-runtime"
workspace_module_dir = workspace_dir / "factory-workspace"

for path in [str(workspace_dir), str(runtime_dir), str(workspace_module_dir)]:
    if path not in sys.path:
        sys.path.insert(0, path)

from control_plane.control_engine import ControlEngine

from workspace_api import WorkspaceAPI
from workspace_session import WorkspaceSession
from workspace_manager import WorkspaceManager
from project_explorer import ProjectExplorer
from command_center import CommandCenter
from workspace_router import WorkspaceRouter
from ai_console import AIConsole
from activity_center import ActivityCenter
from notification_center import NotificationCenter
from output_console import OutputConsole
from terminal_manager import TerminalManager

from task_dashboard import TaskDashboard
from workflow_dashboard import WorkflowDashboard
from agent_dashboard import AgentDashboard
from provider_dashboard import ProviderDashboard
from security_dashboard import SecurityDashboard
from evolution_dashboard import EvolutionDashboard
from project_dashboard import ProjectDashboard
from runtime_dashboard import RuntimeDashboard
from logs_dashboard import LogsDashboard
from metrics_dashboard import MetricsDashboard

from settings_manager import SettingsManager
from preferences import UserPreferences
from shortcuts import KeyboardShortcutsManager
from layout_manager import LayoutManager
from panel_manager import PanelManager
from window_manager import WindowManager
from command_palette import CommandPalette
from search_engine import WorkspaceSearchEngine
from navigation_history import NavigationHistory


class TestWorkspaceEnvironment(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.temp_workspace = Path(self.temp_dir)
        self.control_engine = ControlEngine(workspace_root=self.temp_workspace)
        self.api = WorkspaceAPI(control_engine=self.control_engine, workspace_root=self.temp_workspace)

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    # ------------------------------------------------------------------
    # 1. Workspace API & Isolation
    # ------------------------------------------------------------------
    def test_workspace_api_boot_and_shutdown(self):
        self.assertTrue(self.api.boot())
        self.assertEqual(self.api.get_system_state(), "READY")
        overview = self.api.get_system_overview()
        self.assertIn("system_state", overview)
        self.assertTrue(self.api.shutdown())

    def test_workspace_api_health_and_governance(self):
        health = self.api.get_health_score()
        self.assertTrue(health["healthy"])
        self.assertEqual(health["overall_score"], 100.0)

        decision = self.api.evaluate_task_governance(
            task_type="test_task",
            required_capabilities=["code_generation"]
        )
        self.assertTrue(decision["approved"])

    # ------------------------------------------------------------------
    # 2. Workspace Manager & Session Lifecycle
    # ------------------------------------------------------------------
    def test_workspace_manager_lifecycle(self):
        wm = WorkspaceManager(workspace_root=self.temp_workspace, api=self.api)
        session = wm.open_workspace()
        self.assertIsNotNone(session.session_id)
        self.assertEqual(wm.current_workspace_path, self.temp_workspace.resolve())

        # Switch project
        res = wm.switch_project("project_alpha")
        self.assertEqual(res["project_name"], "project_alpha")
        self.assertEqual(wm.active_session.active_project, "project_alpha")

        # Metadata
        meta = wm.get_workspace_metadata()
        self.assertTrue(meta["is_open"])
        self.assertEqual(meta["active_project"], "project_alpha")

        # Close
        self.assertTrue(wm.close_workspace())

    def test_session_serialization_and_restore(self):
        session = WorkspaceSession(workspace_path=str(self.temp_workspace), active_project="proj_x")
        session.add_opened_file("main.py")
        session.add_opened_file("config.json")

        session_file = self.temp_workspace / ".factory_workspace_session.json"
        self.assertTrue(session.save_to_disk(session_file))

        restored = WorkspaceSession.load_from_disk(session_file)
        self.assertIsNotNone(restored)
        self.assertEqual(restored.active_project, "proj_x")
        self.assertIn("main.py", restored.opened_files)

    # ------------------------------------------------------------------
    # 3. Project Explorer
    # ------------------------------------------------------------------
    def test_project_explorer(self):
        explorer = ProjectExplorer(workspace_root=self.temp_workspace)
        (self.temp_workspace / "projects").mkdir(parents=True, exist_ok=True)
        (self.temp_workspace / "projects" / "test_file.py").write_text("# test", encoding="utf-8")

        nodes = explorer.scan_workspace()
        self.assertIn("Projects", nodes)

        explorer.add_bookmark("projects/test_file.py")
        self.assertIn("projects/test_file.py", explorer.get_bookmarks())

        explorer.add_favorite("projects/test_file.py")
        self.assertIn("projects/test_file.py", explorer.get_favorites())

    # ------------------------------------------------------------------
    # 4. Command Center & Workspace Router
    # ------------------------------------------------------------------
    def test_command_center_execution(self):
        cc = CommandCenter(api=self.api)
        result = cc.execute_command("Create Project", {"name": "demo_app"})
        self.assertEqual(result["status"], "SUCCESS")
        self.assertEqual(result["result"]["project_id"], "demo_app")

        history = cc.get_command_history()
        self.assertEqual(len(history), 1)

    def test_workspace_router(self):
        router = WorkspaceRouter(api=self.api)
        called = []

        def sample_handler(payload):
            called.append(payload)
            return {"handled": True}

        router.register_handler("test_channel", sample_handler)
        res = router.route_command("test_channel", {"key": "val"})
        self.assertEqual(len(res), 1)
        self.assertTrue(res[0]["handled"])

    # ------------------------------------------------------------------
    # 5. AI Console
    # ------------------------------------------------------------------
    def test_ai_console_interactions(self):
        ai = AIConsole(api=self.api)
        res = ai.process_natural_language_prompt("Inspect system architecture")
        self.assertEqual(res["intent"], "inspect_architecture")
        self.assertIn("topology", res["response"])

        q_res = ai.ask_project_question("What is the status of Control Plane?")
        self.assertIn("answer", q_res)

    # ------------------------------------------------------------------
    # 6. Activity, Notifications, Output, Terminal
    # ------------------------------------------------------------------
    def test_activity_center(self):
        ac = ActivityCenter()
        act = ac.record_activity("BUILD", "Compiling factory binaries")
        self.assertEqual(act["type"], "BUILD")

    def test_notification_center(self):
        nc = NotificationCenter(api=self.api)
        n = nc.notify("Alert", "High memory warning", level="Warning", source="ControlEngine")
        self.assertEqual(nc.get_unread_count(), 1)
        nc.mark_as_read(n["id"])
        self.assertEqual(nc.get_unread_count(), 0)

    def test_output_console(self):
        oc = OutputConsole()
        oc.append_log("Agent", "INFO", "Agent initialized")
        logs = oc.get_logs(channel="Agent")
        self.assertEqual(len(logs), 1)
        self.assertEqual(logs[0]["message"], "Agent initialized")

    def test_terminal_manager(self):
        tm = TerminalManager()
        sessions = tm.list_sessions()
        self.assertTrue(len(sessions) >= 1)
        main_id = sessions[0]["session_id"]
        res = tm.execute_command(main_id, "pwd")
        self.assertEqual(res["output"], "/workspace")

    # ------------------------------------------------------------------
    # 7. Dashboards (Task, Workflow, Agent, Provider, Security, Evolution, Project, Runtime, Logs, Metrics)
    # ------------------------------------------------------------------
    def test_dashboards(self):
        # Task Dashboard
        td = TaskDashboard(api=self.api)
        self.assertIn("total_tasks_processed", td.get_task_overview())

        # Workflow Dashboard
        wd = WorkflowDashboard(api=self.api)
        graph = wd.get_workflow_graph("WF-CORE-BUILD")
        self.assertTrue(len(graph["nodes"]) > 0)

        # Agent Dashboard
        ad = AgentDashboard(api=self.api)
        agents = ad.get_agent_list()
        self.assertTrue(len(agents) >= 3)

        # Provider Dashboard
        pd = ProviderDashboard(api=self.api)
        providers = pd.get_connected_providers()
        self.assertTrue(len(providers) >= 4)

        # Security Dashboard
        sd = SecurityDashboard(api=self.api)
        self.assertTrue(sd.get_compliance_status()["enterprise_policy_compliant"])

        # Evolution Dashboard
        ed = EvolutionDashboard(api=self.api)
        self.assertGreater(ed.get_benchmark_scores()["overall_benchmark"], 90.0)

        # Project Dashboard
        prj = ProjectDashboard(api=self.api)
        self.assertEqual(prj.get_release_progress()["version"], "0.14.0")

        # Runtime Dashboard
        rd = RuntimeDashboard(api=self.api)
        telemetry = rd.get_live_telemetry()
        self.assertIn("cpu_utilization_pct", telemetry)

        # Logs Dashboard
        oc = OutputConsole()
        oc.append_log("System", "ERROR", "Test error log")
        ld = LogsDashboard(console=oc)
        counts = ld.get_log_counts_by_level()
        self.assertEqual(counts["ERROR"], 1)

        # Metrics Dashboard
        md = MetricsDashboard(api=self.api)
        self.assertIn("requests_per_second", md.get_throughput_metrics())

    # ------------------------------------------------------------------
    # 8. Settings, Preferences, Shortcuts, Layout, Panel, Window, Command Palette, Search, Nav
    # ------------------------------------------------------------------
    def test_ui_managers_and_search(self):
        # Settings
        sm = SettingsManager()
        self.assertTrue(sm.get_setting("workspace.auto_save"))

        # Preferences
        pref = UserPreferences(theme="dark")
        self.assertEqual(pref.get_theme(), "dark")

        # Shortcuts
        sc = KeyboardShortcutsManager()
        self.assertEqual(sc.get_shortcut_for_action("command_palette.toggle"), "Ctrl+Shift+P")

        # Layout
        lm = LayoutManager()
        self.assertIn("left_sidebar", lm.get_current_layout())

        # Panel
        pm = PanelManager()
        self.assertTrue(pm.get_panel_state("left_sidebar")["visible"])

        # Window
        wm = WindowManager()
        self.assertTrue(len(wm.get_window_states()) >= 1)

        # Command Palette
        cp = CommandPalette()
        results = cp.search_commands("open")
        self.assertTrue(len(results) > 0)

        # Search Engine
        se = WorkspaceSearchEngine(workspace_root=self.temp_workspace)
        se.index_workspace()
        res = se.search("test")
        self.assertIsInstance(res, list)

        # Navigation History
        nav = NavigationHistory()
        nav.navigate_to("project_dashboard")
        nav.navigate_to("agent_dashboard")
        self.assertTrue(nav.can_go_back())
        nav.back()
        self.assertEqual(nav.get_current_view()["view_id"], "project_dashboard")


if __name__ == "__main__":
    unittest.main()
