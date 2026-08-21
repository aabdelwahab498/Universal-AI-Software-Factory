from typing import Dict, Any, List, Optional, Callable
from .system_state import SystemStateMachine, SystemState
from .dependency_graph import DependencyGraphManager

class LifecycleController:
    """
    Manages system boot sequence, initialization ordering, restart policies, and graceful shutdown.
    """
    def __init__(self, state_machine: Optional[SystemStateMachine] = None):
        self.state_machine = state_machine or SystemStateMachine()
        self.dependency_graph = DependencyGraphManager()
        self._initializers: Dict[str, Callable] = {}
        self._shutdown_handlers: Dict[str, Callable] = {}

    def register_subsystem(self, name: str, init_fn: Callable, shutdown_fn: Optional[Callable] = None):
        self._initializers[name] = init_fn
        if shutdown_fn:
            self._shutdown_handlers[name] = shutdown_fn

    def boot(self) -> bool:
        self.state_machine.transition_to(SystemState.INITIALIZING, reason="Boot sequence initiated")
        recovery_order = self.dependency_graph.suggest_recovery_order()

        for name in recovery_order:
            init_fn = self._initializers.get(name)
            if init_fn:
                init_fn()

        self.state_machine.transition_to(SystemState.READY, reason="All registered subsystems initialized successfully")
        return True

    def shutdown(self) -> bool:
        self.state_machine.transition_to(SystemState.SHUTTING_DOWN, reason="Shutdown command received")
        for name, shutdown_fn in reversed(list(self._shutdown_handlers.items())):
            shutdown_fn()
        self.state_machine.transition_to(SystemState.OFFLINE, reason="System offline")
        return True
