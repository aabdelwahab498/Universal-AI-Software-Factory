# factory-engineering/engineering_os/plugin_runtime.py
"""Plugin Runtime - Extensible hooks preparing v0.21 (Visual), v0.22 (Code), and v0.23 (Plugin SDK)."""

from __future__ import annotations
from typing import Dict, List, Any, Callable, Optional


class PluginRuntime:
    """Plugin architecture runtime allowing external extensions for departments, agents, workflows, and metrics."""

    def __init__(self) -> None:
        self._plugins: Dict[str, Dict[str, Any]] = {}
        self._hooks: Dict[str, List[Callable[..., Any]]] = {}

    def register_plugin(self, plugin_id: str, name: str, version: str = "1.0.0", metadata: Optional[Dict[str, Any]] = None) -> bool:
        self._plugins[plugin_id] = {
            "plugin_id": plugin_id,
            "name": name,
            "version": version,
            "metadata": metadata or {},
            "enabled": True
        }
        return True

    def register_hook(self, hook_name: str, callback: Callable[..., Any]) -> None:
        if hook_name not in self._hooks:
            self._hooks[hook_name] = []
        self._hooks[hook_name].append(callback)

    def trigger_hook(self, hook_name: str, *args: Any, **kwargs: Any) -> List[Any]:
        results = []
        for cb in self._hooks.get(hook_name, []):
            results.append(cb(*args, **kwargs))
        return results

    def list_plugins(self) -> List[Dict[str, Any]]:
        return list(self._plugins.values())
