from pathlib import Path
from typing import Dict, Any, List, Optional

from events.event_bus import EventBus

from .system_state import SystemStateMachine, SystemState
from .service_registry import ServiceRegistry
from .dependency_graph import DependencyGraphManager
from .health_manager import HealthManager, HealthScore
from .lifecycle_controller import LifecycleController
from .configuration_manager import ConfigurationManager
from .environment_manager import EnvironmentManager, EnvironmentType
from .feature_flag_manager import FeatureFlagManager
from .resource_manager import ResourceManager
from .task_governor import TaskGovernor, GovernanceDecision
from .policy_orchestrator import PolicyOrchestrator, PolicyResult
from .event_coordinator import EventCoordinator
from .dashboard_api import DashboardAPI
from .runtime_manager import RuntimeManager
from .factory_controller import FactoryController

class ControlEngine:
    """
    Master Operating System Facade & System Coordinator for the Factory Control Plane (Runtime v0.13.0).
    Unifies Orchestrator v0.3, ExecutionEngine v0.4, AgentRuntime v0.5, ProviderDrivers v0.6,
    PluginSDK v0.7, KnowledgeEngine v0.8, CollaborationEngine v0.9, ProjectEngine v0.10,
    SecurityEngine v0.11, and EvolutionEngine v0.12 under a central Operating System layer.
    Does NOT contain business logic; coordinates existing runtime engines.
    """
    def __init__(
        self,
        event_bus: Optional[EventBus] = None,
        workspace_root: Optional[Path] = None,
        env: EnvironmentType = EnvironmentType.DEVELOPMENT
    ):
        self.workspace_root = workspace_root or Path(__file__).resolve().parent.parent.parent
        self.event_bus = event_bus or EventBus()

        self.system_state = SystemStateMachine()
        self.service_registry = ServiceRegistry()
        self.dependency_graph = DependencyGraphManager()
        self.health_manager = HealthManager(service_registry=self.service_registry)
        self.lifecycle_controller = LifecycleController(state_machine=self.system_state)
        self.config_manager = ConfigurationManager()
        self.env_manager = EnvironmentManager(current_env=env)
        self.feature_flags = FeatureFlagManager()
        self.resource_manager = ResourceManager()
        self.task_governor = TaskGovernor(resource_manager=self.resource_manager)
        self.policy_orchestrator = PolicyOrchestrator()
        self.event_coordinator = EventCoordinator(event_bus=self.event_bus)
        self.dashboard_api = DashboardAPI(
            state_machine=self.system_state,
            health_manager=self.health_manager,
            service_registry=self.service_registry,
            resource_manager=self.resource_manager
        )
        self.runtime_manager = RuntimeManager(
            event_bus=self.event_bus,
            workspace_root=self.workspace_root,
            service_registry=self.service_registry
        )
        self.factory_controller = FactoryController(
            state_machine=self.system_state,
            lifecycle_controller=self.lifecycle_controller
        )

    def boot(self) -> bool:
        return self.factory_controller.start_factory()

    def shutdown(self) -> bool:
        return self.factory_controller.stop_factory()

    def get_status(self) -> Dict[str, Any]:
        return self.dashboard_api.get_system_overview()
