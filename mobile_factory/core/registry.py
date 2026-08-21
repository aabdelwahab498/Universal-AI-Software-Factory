"""
Mobile Factory Registries (v1.0.0)
Defines thread-safe ServiceRegistry, PluginRegistry, and unified MobileRegistry components.
"""

from __future__ import annotations
import threading
from typing import Dict, Any, Type, Optional, List
from mobile_factory.core.enums import PluginStatus
from mobile_factory.core.exceptions import ServiceNotFoundError, PluginError


class ServiceRegistry:
    """Thread-safe registry for managing singleton services and infrastructure instances."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._services: Dict[str, Any] = {}

    def register(self, name: str, instance: Any) -> None:
        """Registers a service instance by string identifier."""
        with self._lock:
            self._services[name] = instance

    def get(self, name: str) -> Any:
        """Retrieves a service instance by string identifier."""
        with self._lock:
            if name not in self._services:
                raise ServiceNotFoundError(f"Service '{name}' is not registered.")
            return self._services[name]

    def has(self, name: str) -> bool:
        """Checks if a service is registered."""
        with self._lock:
            return name in self._services

    def list_services(self) -> List[str]:
        """Returns list of all registered service names."""
        with self._lock:
            return sorted(list(self._services.keys()))

    def clear(self) -> None:
        """Clears all registered services."""
        with self._lock:
            self._services.clear()


class PluginDescriptor:
    """Descriptor tracking plugin registration, class type, and active status."""

    def __init__(self, plugin_id: str, plugin_class: Type[Any], version: str = "1.0.0") -> None:
        self.plugin_id = plugin_id
        self.plugin_class = plugin_class
        self.version = version
        self.status = PluginStatus.REGISTERED
        self.instance: Optional[Any] = None


class PluginRegistry:
    """Thread-safe registry for managing, discovering, and instantiating factory plugins."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._plugins: Dict[str, PluginDescriptor] = {}

    def register_plugin(self, plugin_id: str, plugin_class: Type[Any], version: str = "1.0.0") -> None:
        """Registers a plugin class by identifier."""
        with self._lock:
            if plugin_id in self._plugins:
                raise PluginError(f"Plugin '{plugin_id}' is already registered.")
            self._plugins[plugin_id] = PluginDescriptor(plugin_id, plugin_class, version)

    def get_plugin_class(self, plugin_id: str) -> Type[Any]:
        """Retrieves registered plugin class."""
        with self._lock:
            descriptor = self._plugins.get(plugin_id)
            if not descriptor:
                raise PluginError(f"Plugin '{plugin_id}' not found.")
            return descriptor.plugin_class

    def get_plugin_instance(self, plugin_id: str, *args: Any, **kwargs: Any) -> Any:
        """Instantiates or returns active plugin instance."""
        with self._lock:
            descriptor = self._plugins.get(plugin_id)
            if not descriptor:
                raise PluginError(f"Plugin '{plugin_id}' not found.")
            if descriptor.instance is None:
                descriptor.instance = descriptor.plugin_class(*args, **kwargs)
                descriptor.status = PluginStatus.ACTIVE
            return descriptor.instance

    def list_plugins(self) -> List[str]:
        """Returns sorted list of registered plugin IDs."""
        with self._lock:
            return sorted(list(self._plugins.keys()))

    def clear(self) -> None:
        """Clears all plugin registrations."""
        with self._lock:
            self._plugins.clear()


class MobileRegistry:
    """Unified composite registry encapsulating ServiceRegistry and PluginRegistry."""

    def __init__(self) -> None:
        self.services = ServiceRegistry()
        self.plugins = PluginRegistry()

    def clear(self) -> None:
        """Clears both service and plugin registries."""
        self.services.clear()
        self.plugins.clear()
