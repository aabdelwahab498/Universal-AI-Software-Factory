from typing import Dict, Any, Optional
from .system_state import SystemStateMachine, SystemState
from .lifecycle_controller import LifecycleController

class FactoryController:
    """
    Operational controller executing high-level system lifecycle commands.
    """
    def __init__(
        self,
        state_machine: Optional[SystemStateMachine] = None,
        lifecycle_controller: Optional[LifecycleController] = None
    ):
        self.state_machine = state_machine or SystemStateMachine()
        self.lifecycle_controller = lifecycle_controller or LifecycleController(state_machine=self.state_machine)

    def start_factory(self) -> bool:
        return self.lifecycle_controller.boot()

    def stop_factory(self) -> bool:
        return self.lifecycle_controller.shutdown()
