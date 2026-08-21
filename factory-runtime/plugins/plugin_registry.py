from typing import Dict, Any, List, Optional
from .plugin_manifest import PluginManifest
from .sdk.base_plugin import BasePluginSDK

class PluginRegistry:
    def __init__(self):
        self._manifests: Dict[str, PluginManifest] = {}
        self._instances: Dict[str, BasePluginSDK] = {}

    def register(self, manifest: PluginManifest, instance: Optional[BasePluginSDK] = None) -> None:
        self._manifests[manifest.id] = manifest
        if instance:
            self._instances[manifest.id] = instance

    def unregister(self, plugin_id: str) -> bool:
        m_pop = self._manifests.pop(plugin_id, None)
        i_pop = self._instances.pop(plugin_id, None)
        return m_pop is not None or i_pop is not None

    def get_manifest(self, plugin_id: str) -> Optional[PluginManifest]:
        return self._manifests.get(plugin_id)

    def get_instance(self, plugin_id: str) -> Optional[BasePluginSDK]:
        return self._instances.get(plugin_id)

    def list_plugin_ids(self) -> List[str]:
        return list(self._manifests.keys())

    def list_manifests(self) -> List[PluginManifest]:
        return list(self._manifests.values())

    def list_instances(self) -> List[BasePluginSDK]:
        return list(self._instances.values())
