import time
from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

class SystemState(str, Enum):
    INITIALIZING = "INITIALIZING"
    READY = "READY"
    RUNNING = "RUNNING"
    DEGRADED = "DEGRADED"
    MAINTENANCE = "MAINTENANCE"
    UPGRADING = "UPGRADING"
    SHUTTING_DOWN = "SHUTTING_DOWN"
    OFFLINE = "OFFLINE"

@dataclass
class StateTransition:
    from_state: SystemState
    to_state: SystemState
    reason: str
    timestamp: float = field(default_factory=time.time)

class SystemStateMachine:
    """
    Global Factory state machine validating allowed transitions across system lifecycle states.
    """
    ALLOWED_TRANSITIONS: Dict[SystemState, List[SystemState]] = {
        SystemState.INITIALIZING: [SystemState.READY, SystemState.OFFLINE, SystemState.DEGRADED],
        SystemState.READY: [SystemState.RUNNING, SystemState.MAINTENANCE, SystemState.UPGRADING, SystemState.SHUTTING_DOWN, SystemState.DEGRADED],
        SystemState.RUNNING: [SystemState.READY, SystemState.DEGRADED, SystemState.MAINTENANCE, SystemState.SHUTTING_DOWN],
        SystemState.DEGRADED: [SystemState.READY, SystemState.RUNNING, SystemState.MAINTENANCE, SystemState.SHUTTING_DOWN],
        SystemState.MAINTENANCE: [SystemState.READY, SystemState.OFFLINE],
        SystemState.UPGRADING: [SystemState.READY, SystemState.DEGRADED],
        SystemState.SHUTTING_DOWN: [SystemState.OFFLINE],
        SystemState.OFFLINE: [SystemState.INITIALIZING]
    }

    def __init__(self, initial_state: SystemState = SystemState.INITIALIZING):
        self._current_state = initial_state
        self._history: List[StateTransition] = []

    @property
    def current_state(self) -> SystemState:
        return self._current_state

    def transition_to(self, new_state: SystemState, reason: str = "") -> bool:
        if new_state == self._current_state:
            return True

        allowed = self.ALLOWED_TRANSITIONS.get(self._current_state, [])
        if new_state not in allowed:
            raise ValueError(f"Invalid state transition from {self._current_state} to {new_state}")

        trans = StateTransition(from_state=self._current_state, to_state=new_state, reason=reason)
        self._history.append(trans)
        self._current_state = new_state
        return True

    def get_history(self) -> List[StateTransition]:
        return list(self._history)
