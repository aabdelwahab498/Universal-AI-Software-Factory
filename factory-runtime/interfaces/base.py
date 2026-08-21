from abc import ABC, abstractmethod
from pathlib import Path
from typing import Dict, Any, List, Optional

class BaseAgent(ABC):
    def __init__(self, agent_name: str, manifest_path: Optional[Path] = None):
        self.agent_name = agent_name
        self.manifest_path = manifest_path

    @abstractmethod
    async def execute_task(self, task_input: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a task given context and inputs."""
        pass

    async def initialize(self, config: Optional[Dict[str, Any]] = None) -> bool:
        """Initialize agent instance."""
        return True

    async def execute(self, task_input: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute agent task (delegates to execute_task by default)."""
        return await self.execute_task(task_input, context)

    async def validate(self, task_input: Dict[str, Any]) -> bool:
        """Validate task input parameters."""
        return True

    async def health(self) -> Dict[str, Any]:
        """Return agent health status."""
        return {"status": "HEALTHY", "agent_name": self.agent_name}

    async def shutdown(self) -> None:
        """Gracefully shutdown agent."""
        pass

    async def resume(self, session_data: Dict[str, Any]) -> bool:
        """Resume agent execution state."""
        return True

    async def cancel(self) -> bool:
        """Cancel active agent execution."""
        return True

    async def cleanup(self) -> None:
        """Clean up transient agent resources."""
        pass

class BaseProvider(ABC):
    def __init__(self, provider_name: str, config: Optional[Dict[str, Any]] = None):
        self.provider_name = provider_name
        self.provider_id = provider_name
        self.config = config or {}
        self.is_connected = False

    async def initialize(self, config: Optional[Dict[str, Any]] = None) -> bool:
        if config:
            self.config.update(config)
        return True

    async def connect(self) -> bool:
        self.is_connected = True
        return True

    @abstractmethod
    async def invoke(self, prompt: str, system_message: Optional[str] = None, **kwargs) -> str:
        """Invoke provider with prompt."""
        pass

    @abstractmethod
    def supports_model(self, model_name: str) -> bool:
        """Check if model is supported by provider."""
        pass

class BasePlugin(ABC):
    def __init__(self, plugin_name: str, config: Optional[Dict[str, Any]] = None):
        self.plugin_name = plugin_name
        self.plugin_id = plugin_name
        self.config = config or {}

    @abstractmethod
    def initialize(self, runtime_context: Dict[str, Any]) -> None:
        """Initialize plugin with runtime context."""
        pass

    @abstractmethod
    async def execute(self, action: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Execute plugin action."""
        pass

    async def health(self) -> Dict[str, Any]:
        """Return plugin health status."""
        return {"status": "HEALTHY", "plugin_name": self.plugin_name}

    def metadata(self) -> Dict[str, Any]:
        """Return plugin metadata dictionary."""
        return {"id": self.plugin_name, "name": self.plugin_name, "version": "1.0.0"}

    async def shutdown(self) -> None:
        """Gracefully shutdown plugin."""
        pass

class BaseDriver(ABC):
    def __init__(self, driver_name: str):
        self.driver_name = driver_name

    @abstractmethod
    async def connect(self) -> bool:
        """Establish driver connection."""
        pass

    @abstractmethod
    async def disconnect(self) -> None:
        """Close driver connection."""
        pass
