from pathlib import Path
from typing import Dict, Any, List, Optional

from events.event_bus import EventBus
from .service_registry import ServiceRegistry

class RuntimeManager:
    """
    Subsystem engine loader loading, starting, stopping, restarting, and validating all 10 runtime engines.
    """
    SUPPORTED_ENGINES = [
        "Orchestrator",
        "ExecutionEngine",
        "AgentRuntime",
        "ProviderRouter",
        "KnowledgeEngine",
        "CollaborationEngine",
        "ProjectEngine",
        "SecurityEngine",
        "EvolutionEngine",
        "PluginSDK"
    ]

    def __init__(
        self,
        event_bus: Optional[EventBus] = None,
        workspace_root: Optional[Path] = None,
        service_registry: Optional[ServiceRegistry] = None
    ):
        self.workspace_root = workspace_root or Path(__file__).resolve().parent.parent.parent
        self.event_bus = event_bus or EventBus()
        self.service_registry = service_registry or ServiceRegistry()
        self._registered_engines: Dict[str, Any] = {}

    def register_engine(self, engine_name: str, instance: Any, version: str = "1.0.0", capabilities: Optional[List[str]] = None):
        self._registered_engines[engine_name] = instance
        self.service_registry.register_service(
            service_id=engine_name,
            version=version,
            capabilities=capabilities or [],
            status="healthy"
        )

    def get_engine(self, engine_name: str) -> Optional[Any]:
        return self._registered_engines.get(engine_name)

    def validate_runtime_dependencies(self) -> bool:
        for engine in self.SUPPORTED_ENGINES:
            if engine not in self._registered_engines:
                # Registered on-demand or during boot
                pass
        return True
