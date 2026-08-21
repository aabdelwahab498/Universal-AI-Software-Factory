"""
Workspace API (v0.14.0)
Strict API boundary connecting the Workspace layer exclusively to ControlEngine (v0.13).
Zero direct dependencies on ExecutionEngine, KnowledgeEngine, SecurityEngine, EvolutionEngine, or Provider drivers.
"""

from pathlib import Path
from typing import Dict, Any, List, Optional
import sys

# Ensure factory-runtime control plane and security can be imported if needed
runtime_dir = Path(__file__).resolve().parent.parent / "factory-runtime"
if str(runtime_dir) not in sys.path:
    sys.path.insert(0, str(runtime_dir))

try:
    from control_plane.control_engine import ControlEngine
except ImportError:
    from factory_runtime.control_plane.control_engine import ControlEngine

try:
    from security.permission_engine import PermissionAction
    from security.identity_manager import IdentityType
    from security.access_control import SecurityRole
except ImportError:
    from factory_runtime.security.permission_engine import PermissionAction
    from factory_runtime.security.identity_manager import IdentityType
    from factory_runtime.security.access_control import SecurityRole

from events.event_bus import BaseEvent


class WorkspaceAPI:
    """
    Primary API Facade for Factory Workspace.
    Communicates ONLY with ControlEngine.
    """

    def __init__(self, control_engine: Optional[ControlEngine] = None, workspace_root: Optional[Path] = None):
        self.workspace_root = workspace_root or Path(__file__).resolve().parent.parent
        self.control_engine = control_engine or ControlEngine(workspace_root=self.workspace_root)
        
        # Ensure default workspace_user identity is registered in SecurityEngine for TaskGovernor checks
        try:
            sec_engine = self.control_engine.task_governor.security_engine
            sec_engine.register_identity(
                name="workspace_user",
                identity_type=IdentityType.HUMAN,
                roles=[SecurityRole.SYSTEM_ADMIN],
                custom_id="workspace_user"
            )
        except Exception as e:
            pass

    def boot(self) -> bool:
        """Boots the ControlEngine and underlying registered subsystems."""
        return self.control_engine.boot()

    def shutdown(self) -> bool:
        """Shuts down the ControlEngine gracefully."""
        return self.control_engine.shutdown()

    def get_system_overview(self) -> Dict[str, Any]:
        """Gets overall system overview telemetry from ControlEngine."""
        return self.control_engine.get_status()

    def get_system_state(self) -> str:
        """Gets current state string of the system state machine."""
        return self.control_engine.system_state.current_state.value

    def get_health_score(self) -> Dict[str, Any]:
        """Evaluates health of the system via ControlEngine's HealthManager."""
        health = self.control_engine.health_manager.evaluate_system_health()
        return {
            "overall_score": health.overall_score,
            "healthy": health.healthy,
            "degraded_reasons": health.degraded_reasons
        }

    def list_services(self) -> List[Dict[str, Any]]:
        """Lists registered subsystem services in ServiceRegistry."""
        services = self.control_engine.service_registry.list_services()
        return [
            {
                "service_id": s.service_id,
                "version": s.version,
                "status": s.status,
                "capabilities": s.capabilities,
                "last_heartbeat": s.last_heartbeat
            }
            for s in services
        ]

    def get_architecture_topology(self) -> Dict[str, Any]:
        """Retrieves system topology and recovery order from ControlEngine."""
        return {
            "topology": self.control_engine.dependency_graph.visualize_topology(),
            "recovery_order": self.control_engine.dependency_graph.suggest_recovery_order()
        }

    def evaluate_task_governance(self, task_type: str, required_capabilities: List[str], resource_cost: float = 1.0) -> Dict[str, Any]:
        """Submits a task request to TaskGovernor for approval."""
        decision = self.control_engine.task_governor.evaluate_task(
            actor_id="workspace_user",
            action=PermissionAction.EXECUTE,
            resource_path=task_type
        )
        return {
            "approved": decision.approved,
            "reason": decision.reason,
            "allocated_resources": {"cost": resource_cost}
        }

    def get_resource_status(self) -> Dict[str, Any]:
        """Gets resource allocation and telemetry from ControlEngine's ResourceManager."""
        return self.control_engine.resource_manager.get_status()

    def get_feature_flags(self) -> Dict[str, bool]:
        """Retrieves feature flag states."""
        return self.control_engine.feature_flags.get_all_flags()

    def get_environment_info(self) -> Dict[str, Any]:
        """Retrieves active deployment environment information."""
        return self.control_engine.env_manager.get_environment_info()

    def publish_event(self, event_type: str, payload: Dict[str, Any]) -> bool:
        """Publishes an event through ControlEngine's EventCoordinator and EventBus."""
        self.control_engine.event_coordinator.record_event(event_name=event_type, payload=payload)
        event = BaseEvent(name=event_type, payload=payload)
        self.control_engine.event_bus.publish_sync(event)
        return True

    def subscribe_event(self, event_type: str, handler: Any):
        """Subscribes a listener handler to an event type."""
        self.control_engine.event_bus.subscribe(event_type, handler)
