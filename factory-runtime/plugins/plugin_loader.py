import sys
import importlib
import importlib.util
from pathlib import Path
from typing import Dict, Any, Optional, Type
from .plugin_manifest import PluginManifest
from .sdk.base_plugin import BasePluginSDK

class PluginLoaderError(Exception):
    pass

class PluginLoader:
    def __init__(self):
        self._loaded_modules: Dict[str, Any] = {}

    def load_plugin_module(self, plugin_dir: Path, manifest: PluginManifest) -> Type[BasePluginSDK]:
        entry_path = plugin_dir / manifest.entrypoint
        if not entry_path.exists():
            raise PluginLoaderError(f"Entrypoint file '{manifest.entrypoint}' not found in {plugin_dir}")

        module_name = f"factory_plugin_{manifest.id}"
        spec = importlib.util.spec_from_file_location(module_name, str(entry_path))
        if not spec or not spec.loader:
            raise PluginLoaderError(f"Failed to create spec for entrypoint '{entry_path}'")

        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)

        self._loaded_modules[manifest.id] = module

        # Find BasePluginSDK subclass in module
        plugin_cls = None
        for attr_name in dir(module):
            attr = getattr(module, attr_name)
            if isinstance(attr, type) and issubclass(attr, BasePluginSDK) and attr is not BasePluginSDK:
                plugin_cls = attr
                break

        if not plugin_cls:
            raise PluginLoaderError(f"No BasePluginSDK subclass found in plugin entrypoint module '{manifest.entrypoint}'")

        return plugin_cls

    def hot_reload_plugin(self, plugin_dir: Path, manifest: PluginManifest) -> Type[BasePluginSDK]:
        module_name = f"factory_plugin_{manifest.id}"
        if module_name in sys.modules:
            del sys.modules[module_name]
        self._loaded_modules.pop(manifest.id, None)
        importlib.invalidate_caches()

        # Remove pycache if exists
        pycache_dir = plugin_dir / "__pycache__"
        if pycache_dir.exists():
            try:
                for item in pycache_dir.glob("*"):
                    item.unlink(missing_ok=True)
            except Exception:
                pass

        return self.load_plugin_module(plugin_dir, manifest)
