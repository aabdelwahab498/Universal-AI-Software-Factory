from abc import ABC, abstractmethod
from typing import Dict, Any, Optional

class BasePluginSDK(ABC):
    """
    Master SDK Abstract Base Class for Factory Plugins.
    All extension plugins implement this contract.
    """
    def __init__(self, plugin_id: str, config: Optional[Dict[str, Any]] = None):
        self.plugin_id = plugin_id
        self.config = config or {}
        self.is_initialized = False

    def initialize(self, runtime_context: Dict[str, Any]) -> None:
        """Initialize plugin with runtime context."""
        self.is_initialized = True

    @abstractmethod
    async def execute(self, action: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Execute plugin action or extension handler."""
        pass

    async def health(self) -> Dict[str, Any]:
        """Return plugin health telemetry."""
        return {"status": "HEALTHY", "plugin_id": self.plugin_id, "initialized": self.is_initialized}

    def metadata(self) -> Dict[str, Any]:
        """Return metadata summary."""
        return {
            "id": self.plugin_id,
            "name": self.config.get("name", self.plugin_id),
            "version": self.config.get("version", "1.0.0"),
            "author": self.config.get("author", "Factory Contributor")
        }

    async def shutdown(self) -> None:
        """Gracefully release plugin resources."""
        self.is_initialized = False
