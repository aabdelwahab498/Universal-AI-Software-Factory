import sys
import asyncio
import unittest
import tempfile
import shutil
from pathlib import Path

# Add workspace root and factory-runtime to path
workspace_dir = Path(__file__).resolve().parent.parent
runtime_dir = workspace_dir / "factory-runtime"

if str(runtime_dir) not in sys.path:
    sys.path.insert(0, str(runtime_dir))
if str(workspace_dir) not in sys.path:
    sys.path.insert(0, str(workspace_dir))

from events.event_bus import (
    EventBus,
    PluginInstalled,
    PluginLoaded,
    PluginEnabled,
    PluginDisabled,
    PluginRemoved,
    PluginFailed
)

from plugins.plugin_manifest import PluginManifest
from plugins.extension_points import ExtensionPointRegistry, ExtensionPointType
from plugins.plugin_lifecycle import PluginLifecycleManager, PluginLifecycleState, InvalidPluginTransitionError
from plugins.plugin_validator import PluginValidator, PluginValidationError, PluginSecurityViolationError
from plugins.plugin_installer import PluginInstaller, PluginDependencyError
from plugins.plugin_registry import PluginRegistry
from plugins.plugin_loader import PluginLoader
from plugins.plugin_marketplace import PluginMarketplace, MarketplacePackage
from plugins.plugin_manager import PluginManager

from plugins.sdk.base_plugin import BasePluginSDK
from plugins.sdk.base_agent_plugin import BaseAgentPlugin
from plugins.sdk.base_provider_plugin import BaseProviderPlugin
from plugins.sdk.base_command_plugin import BaseCommandPlugin
from plugins.sdk.base_workflow_plugin import BaseWorkflowPlugin
from plugins.sdk.base_tool_plugin import BaseToolPlugin
from plugins.sdk.base_template_plugin import BaseTemplatePlugin

class DummyCustomPlugin(BasePluginSDK):
    async def execute(self, action: str, payload: dict) -> dict:
        return {"status": "SUCCESS", "action": action, "payload": payload}

class TestPluginSDK(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.temp_workspace = Path(self.temp_dir)

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_plugin_manifest_parsing(self):
        manifest_file = self.temp_workspace / "plugin.json"
        manifest_file.write_text(
            '{"id": "my_plugin", "name": "My Plugin", "version": "1.1.0", "dependencies": {"core": ">=0.1.0"}}',
            encoding="utf-8"
        )

        manifest = PluginManifest.load_from_file(manifest_file)
        self.assertEqual(manifest.id, "my_plugin")
        self.assertEqual(manifest.name, "My Plugin")
        self.assertEqual(manifest.version, "1.1.0")

    def test_extension_points_registry(self):
        epr = ExtensionPointRegistry()
        epr.register_extension("p1", ExtensionPointType.COMMAND, "run_test", lambda: "ok")

        exts = epr.get_extensions(ExtensionPointType.COMMAND)
        self.assertEqual(len(exts), 1)
        self.assertEqual(exts[0].name, "run_test")

        epr.unregister_plugin_extensions("p1")
        self.assertEqual(len(epr.get_extensions(ExtensionPointType.COMMAND)), 0)

    def test_plugin_lifecycle_state_transitions(self):
        plm = PluginLifecycleManager()
        self.assertEqual(plm.get_state("p1"), PluginLifecycleState.INSTALLED)

        plm.transition_to("p1", PluginLifecycleState.LOADED)
        self.assertEqual(plm.get_state("p1"), PluginLifecycleState.LOADED)

        plm.transition_to("p1", PluginLifecycleState.ENABLED)
        self.assertEqual(plm.get_state("p1"), PluginLifecycleState.ENABLED)

        with self.assertRaises(InvalidPluginTransitionError):
            plm.transition_to("p1", PluginLifecycleState.INSTALLED)

    def test_sdk_base_plugin(self):
        inst = DummyCustomPlugin("p1")
        inst.initialize({"env": "test"})
        self.assertTrue(inst.is_initialized)

        res = asyncio.run(inst.execute("run", {"param": 1}))
        self.assertEqual(res["status"], "SUCCESS")

        health = asyncio.run(inst.health())
        self.assertEqual(health["status"], "HEALTHY")

    def test_sdk_agent_plugin(self):
        inst = BaseAgentPlugin("agent_p1", config={"agent_type": "qa_agent"})
        res = asyncio.run(inst.execute("analyze", {}))
        self.assertEqual(res["agent_type"], "qa_agent")

    def test_sdk_provider_plugin(self):
        inst = BaseProviderPlugin("provider_p1", config={"provider_type": "deepseek"})
        res = asyncio.run(inst.execute("complete", {}))
        self.assertEqual(res["provider_type"], "deepseek")

    def test_sdk_command_plugin(self):
        inst = BaseCommandPlugin("cmd_p1", config={"command_name": "build_app"})
        res = asyncio.run(inst.execute("run_cmd", {}))
        self.assertEqual(res["command_name"], "build_app")

    def test_sdk_workflow_plugin(self):
        inst = BaseWorkflowPlugin("wf_p1", config={"step_name": "compile"})
        res = asyncio.run(inst.execute("run_step", {}))
        self.assertEqual(res["workflow_step"], "compile")

    def test_sdk_tool_plugin(self):
        inst = BaseToolPlugin("tool_p1", config={"tool_name": "linter"})
        res = asyncio.run(inst.execute("lint", {}))
        self.assertEqual(res["tool_name"], "linter")

    def test_sdk_template_plugin(self):
        inst = BaseTemplatePlugin("tpl_p1", config={"template_name": "nextjs_starter"})
        res = asyncio.run(inst.execute("scaffold", {}))
        self.assertEqual(res["template_name"], "nextjs_starter")

    def test_plugin_validator_manifest(self):
        validator = PluginValidator(allowed_workspace_root=self.temp_workspace)
        valid_m = PluginManifest(id="valid_id", name="Valid")
        self.assertTrue(validator.validate_manifest(valid_m))

        invalid_m = PluginManifest(id="invalid id!!", name="Invalid")
        with self.assertRaises(PluginValidationError):
            validator.validate_manifest(invalid_m)

    def test_plugin_validator_sandboxing(self):
        validator = PluginValidator(allowed_workspace_root=self.temp_workspace)
        m = PluginManifest(id="p1", name="P1")

        safe_path = self.temp_workspace / "subfolder" / "file.txt"
        self.assertTrue(validator.validate_security_sandbox(safe_path, m))

    def test_plugin_validator_forbidden_path(self):
        validator = PluginValidator(allowed_workspace_root=self.temp_workspace)
        m = PluginManifest(id="p1", name="P1", permissions=["forbidden/*"])

        forbidden_path = self.temp_workspace / "forbidden" / "secret.txt"
        forbidden_path.parent.mkdir(parents=True, exist_ok=True)

        with self.assertRaises(PluginSecurityViolationError):
            validator.validate_security_sandbox(forbidden_path, m)

    def test_plugin_installer_dependency_graph(self):
        installer = PluginInstaller()
        p1 = PluginManifest(id="p1", name="P1", dependencies={"p2": ">=1.0.0"})
        p2 = PluginManifest(id="p2", name="P2", version="1.0.0")

        order = installer.resolve_dependencies(p1, [p1, p2])
        self.assertEqual(order, ["p2", "p1"])

    def test_plugin_installer_version_match(self):
        installer = PluginInstaller()
        self.assertTrue(installer.check_version_match(">=1.0.0", "1.2.0"))
        self.assertFalse(installer.check_version_match(">=2.0.0", "1.2.0"))

    def test_plugin_installer_conflict_detection(self):
        installer = PluginInstaller()
        p1 = PluginManifest(id="p1", name="P1", dependencies={"p2": ">=2.0.0"})
        p2 = PluginManifest(id="p2", name="P2", version="1.0.0")

        with self.assertRaises(PluginDependencyError):
            installer.resolve_dependencies(p1, [p1, p2])

    def test_plugin_installer_circular_dependency(self):
        installer = PluginInstaller()
        p1 = PluginManifest(id="p1", name="P1", dependencies={"p2": ">=1.0.0"})
        p2 = PluginManifest(id="p2", name="P2", dependencies={"p1": ">=1.0.0"})

        with self.assertRaises(PluginDependencyError):
            installer.resolve_dependencies(p1, [p1, p2])

    def test_plugin_registry(self):
        reg = PluginRegistry()
        m = PluginManifest(id="p1", name="P1")
        inst = DummyCustomPlugin("p1")

        reg.register(m, inst)
        self.assertEqual(reg.get_manifest("p1"), m)
        self.assertEqual(reg.get_instance("p1"), inst)

        reg.unregister("p1")
        self.assertIsNone(reg.get_manifest("p1"))

    def test_plugin_loader_discovery(self):
        loader = PluginLoader()
        plugin_dir = self.temp_workspace / "my_plugin_folder"
        plugin_dir.mkdir()
        entry_file = plugin_dir / "plugin.py"
        entry_file.write_text(
            "from plugins.sdk.base_plugin import BasePluginSDK\n"
            "class MyDynamicPlugin(BasePluginSDK):\n"
            "    async def execute(self, action, payload):\n"
            "        return {'status': 'DYNAMIC_OK'}\n",
            encoding="utf-8"
        )

        m = PluginManifest(id="dyn_p1", name="Dyn", entrypoint="plugin.py")
        cls_type = loader.load_plugin_module(plugin_dir, m)
        inst = cls_type("dyn_p1")
        res = asyncio.run(inst.execute("test", {}))
        self.assertEqual(res["status"], "DYNAMIC_OK")

    def test_plugin_loader_hot_reload(self):
        loader = PluginLoader()
        plugin_dir = self.temp_workspace / "hot_plugin_folder"
        plugin_dir.mkdir()
        entry_file = plugin_dir / "plugin.py"
        entry_file.write_text(
            "from plugins.sdk.base_plugin import BasePluginSDK\n"
            "class HotPlugin(BasePluginSDK):\n"
            "    async def execute(self, action, payload):\n"
            "        return {'version': 1}\n",
            encoding="utf-8"
        )

        m = PluginManifest(id="hot_p1", name="Hot", entrypoint="plugin.py")
        cls_v1 = loader.load_plugin_module(plugin_dir, m)
        self.assertEqual(asyncio.run(cls_v1("hot_p1").execute("a", {}))["version"], 1)

        # Update file content
        entry_file.write_text(
            "from plugins.sdk.base_plugin import BasePluginSDK\n"
            "class HotPlugin(BasePluginSDK):\n"
            "    async def execute(self, action, payload):\n"
            "        return {'version': 2}\n",
            encoding="utf-8"
        )

        cls_v2 = loader.hot_reload_plugin(plugin_dir, m)
        self.assertEqual(asyncio.run(cls_v2("hot_p1").execute("a", {}))["version"], 2)

    def test_plugin_marketplace_search_and_get(self):
        mp = PluginMarketplace()
        pkgs = mp.search(query="Security")
        self.assertTrue(len(pkgs) >= 1)
        self.assertEqual(pkgs[0].manifest.id, "security_auditor")

    def test_plugin_marketplace_ratings(self):
        mp = PluginMarketplace()
        new_rating = mp.rate_package("code_analyzer", 3.0)
        self.assertTrue(new_rating < 4.9)

    def test_plugin_marketplace_digital_signature(self):
        mp = PluginMarketplace()
        self.assertTrue(mp.verify_digital_signature("code_analyzer"))

    def test_plugin_manager_enable_disable_remove(self):
        pm = PluginManager(workspace_root=self.temp_workspace)
        m = PluginManifest(id="p1", name="P1")
        inst = DummyCustomPlugin("p1")

        pm.register_plugin_instance(m, inst)
        pm.load_plugin(m, inst)
        pm.enable_plugin("p1")
        self.assertEqual(pm.lifecycle.get_state("p1"), PluginLifecycleState.ENABLED)

        pm.disable_plugin("p1")
        self.assertEqual(pm.lifecycle.get_state("p1"), PluginLifecycleState.DISABLED)

        pm.remove_plugin("p1")
        self.assertEqual(pm.lifecycle.get_state("p1"), PluginLifecycleState.REMOVED)

    def test_event_bus_plugin_notifications(self):
        bus = EventBus()
        events = []

        def handler(evt):
            events.append(evt)

        bus.subscribe(PluginInstalled, handler)

        pm = PluginManager(event_bus=bus, workspace_root=self.temp_workspace)
        m = PluginManifest(id="p1", name="P1")
        inst = DummyCustomPlugin("p1")

        pm.register_plugin_instance(m, inst)
        self.assertEqual(len(events), 1)

    def test_full_plugin_platform_integration(self):
        pm = PluginManager(workspace_root=self.temp_workspace)
        m = PluginManifest(id="agent_plugin", name="Custom Agent Plugin")
        inst = BaseAgentPlugin("agent_plugin", config={"agent_type": "custom_sec"})

        pm.register_plugin_instance(m, inst)
        pm.load_plugin(m, inst)
        pm.enable_plugin("agent_plugin")

        res = asyncio.run(pm.execute_plugin("agent_plugin", "audit_code", {"path": "src/"}))
        self.assertEqual(res["status"], "COMPLETED")
        self.assertEqual(res["agent_type"], "custom_sec")

if __name__ == "__main__":
    unittest.main()
