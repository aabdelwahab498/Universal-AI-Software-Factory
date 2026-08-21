from typing import Dict, Any, List, Optional
from .system_state import SystemStateMachine
from .health_manager import HealthManager
from .service_registry import ServiceRegistry
from .resource_manager import ResourceManager

class DashboardAPI:
    """
    Internal telemetry and monitoring API exposing factory metrics, health status, and active subsystems.
    """
    def __init__(
        self,
        state_machine: Optional[SystemStateMachine] = None,
        health_manager: Optional[HealthManager] = None,
        service_registry: Optional[ServiceRegistry] = None,
        resource_manager: Optional[ResourceManager] = None
    ):
        self.state_machine = state_machine or SystemStateMachine()
        self.service_registry = service_registry or ServiceRegistry()
        self.health_manager = health_manager or HealthManager(service_registry=self.service_registry)
        self.resource_manager = resource_manager or ResourceManager()

    def get_system_overview(self) -> Dict[str, Any]:
        health = self.health_manager.evaluate_system_health()
        return {
            "system_state": self.state_machine.current_state.value,
            "overall_health_score": health.overall_score,
            "healthy": health.healthy,
            "subsystems_count": len(self.service_registry.list_services()),
            "resources": self.resource_manager.get_status(),
            "degraded_reasons": health.degraded_reasons
        }
