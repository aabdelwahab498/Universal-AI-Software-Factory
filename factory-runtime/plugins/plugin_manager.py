import sys
import asyncio
from pathlib import Path
from typing import Dict, Any, List, Optional, Type

from events.event_bus import (
    EventBus,
    PluginInstalled,
    PluginLoaded,
    PluginEnabled,
    PluginDisabled,
    PluginUpdated,
    PluginRemoved,
    PluginFailed,
    PluginReloaded
)

from .plugin_manifest import PluginManifest
from .extension_points import ExtensionPointRegistry, ExtensionPointType
from .plugin_lifecycle import PluginLifecycleManager, PluginLifecycleState
from .plugin_validator import PluginValidator
from .plugin_installer import PluginInstaller
from .plugin_registry import PluginRegistry
from .plugin_loader import PluginLoader
from .plugin_marketplace import PluginMarketplace
from .sdk.base_plugin import BasePluginSDK

class PluginManager:
    """
    Master Gateway & Facade for the Plugin SDK & Extension Framework (Runtime v0.7.0).
    Orchestrates installation, loading, lifecycle, extension points, security sandboxing,
    marketplace integration, and event bus notifications.
    """
    def __init__(
        self,
        event_bus: Optional[EventBus] = None,
        workspace_root: Optional[Path] = None
    ):
        self.workspace_root = workspace_root or Path(__file__).resolve().parent.parent.parent
        self.event_bus = event_bus or EventBus()

        self.registry = PluginRegistry()
        self.lifecycle = PluginLifecycleManager()
        self.validator = PluginValidator(allowed_workspace_root=self.workspace_root)
        self.installer = PluginInstaller()
        self.loader = PluginLoader()
        self.extension_points = ExtensionPointRegistry()
        self.marketplace = PluginMarketplace()

    def register_plugin_instance(
        self,
        manifest: PluginManifest,
        instance: BasePluginSDK
    ) -> None:
        """Direct programmatic plugin registration for SDK extensions."""
        self.validator.validate_manifest(manifest)
        self.registry.register(manifest, instance)
        self.installer.register_installed(manifest)
        self.lifecycle.set_state(manifest.id, PluginLifecycleState.INSTALLED)
        self.event_bus.publish_sync(PluginInstalled(payload={"plugin_id": manifest.id}))

    def load_plugin(self, manifest: PluginManifest, instance: BasePluginSDK, runtime_context: Optional[Dict[str, Any]] = None) -> None:
        self.lifecycle.transition_to(manifest.id, PluginLifecycleState.LOADED)
        instance.initialize(runtime_context or {})
        self.event_bus.publish_sync(PluginLoaded(payload={"plugin_id": manifest.id}))

    def enable_plugin(self, plugin_id: str) -> None:
        manifest = self.registry.get_manifest(plugin_id)
        if not manifest:
            raise RuntimeError(f"Plugin '{plugin_id}' not found")
        self.lifecycle.transition_to(plugin_id, PluginLifecycleState.ENABLED)
        self.event_bus.publish_sync(PluginEnabled(payload={"plugin_id": plugin_id}))

    def disable_plugin(self, plugin_id: str) -> None:
        manifest = self.registry.get_manifest(plugin_id)
        if not manifest:
            raise RuntimeError(f"Plugin '{plugin_id}' not found")
        self.lifecycle.transition_to(plugin_id, PluginLifecycleState.DISABLED)
        self.event_bus.publish_sync(PluginDisabled(payload={"plugin_id": plugin_id}))

    def remove_plugin(self, plugin_id: str) -> None:
        manifest = self.registry.get_manifest(plugin_id)
        if manifest:
            self.extension_points.unregister_plugin_extensions(plugin_id)
            self.registry.unregister(plugin_id)
            self.installer.unregister_installed(plugin_id)
            self.lifecycle.set_state(plugin_id, PluginLifecycleState.REMOVED)
            self.event_bus.publish_sync(PluginRemoved(payload={"plugin_id": plugin_id}))

    def reload_plugin(self, plugin_id: str) -> None:
        manifest = self.registry.get_manifest(plugin_id)
        if manifest:
            self.event_bus.publish_sync(PluginReloaded(payload={"plugin_id": plugin_id}))

    async def execute_plugin(self, plugin_id: str, action: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        instance = self.registry.get_instance(plugin_id)
        if not instance:
            raise RuntimeError(f"Plugin instance '{plugin_id}' not loaded or registered")
        state = self.lifecycle.get_state(plugin_id)
        if state not in [PluginLifecycleState.LOADED, PluginLifecycleState.ENABLED, PluginLifecycleState.RUNNING]:
            raise RuntimeError(f"Plugin '{plugin_id}' is in state {state.value} and cannot be executed")

        self.lifecycle.set_state(plugin_id, PluginLifecycleState.RUNNING)
        try:
            res = await instance.execute(action, payload)
            self.lifecycle.set_state(plugin_id, PluginLifecycleState.ENABLED)
            return res
        except Exception as e:
            self.lifecycle.set_state(plugin_id, PluginLifecycleState.FAILED)
            self.event_bus.publish_sync(PluginFailed(payload={"plugin_id": plugin_id, "error": str(e)}))
            raise e

    def get_status_summary(self, plugin_id: str) -> Dict[str, Any]:
        manifest = self.registry.get_manifest(plugin_id)
        instance = self.registry.get_instance(plugin_id)
        return {
            "plugin_id": plugin_id,
            "manifest": manifest.to_dict() if manifest else None,
            "state": self.lifecycle.get_state(plugin_id).value,
            "is_initialized": instance.is_initialized if instance else False
        }
