from enum import Enum
from typing import Dict, Set, Any, Optional

class AgentLifecycleState(str, Enum):
    REGISTERED = "REGISTERED"
    LOADED = "LOADED"
    IDLE = "IDLE"
    BUSY = "BUSY"
    WAITING = "WAITING"
    PAUSED = "PAUSED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    RESTARTING = "RESTARTING"
    DISABLED = "DISABLED"
    SHUTDOWN = "SHUTDOWN"

class InvalidAgentTransitionError(Exception):
    """Raised when an illegal agent state transition is attempted."""
    pass

class LifecycleManager:
    VALID_TRANSITIONS: Dict[AgentLifecycleState, Set[AgentLifecycleState]] = {
        AgentLifecycleState.REGISTERED: {AgentLifecycleState.LOADED, AgentLifecycleState.DISABLED, AgentLifecycleState.SHUTDOWN},
        AgentLifecycleState.LOADED: {AgentLifecycleState.IDLE, AgentLifecycleState.DISABLED, AgentLifecycleState.SHUTDOWN},
        AgentLifecycleState.IDLE: {AgentLifecycleState.BUSY, AgentLifecycleState.PAUSED, AgentLifecycleState.DISABLED, AgentLifecycleState.SHUTDOWN},
        AgentLifecycleState.BUSY: {AgentLifecycleState.IDLE, AgentLifecycleState.WAITING, AgentLifecycleState.COMPLETED, AgentLifecycleState.FAILED, AgentLifecycleState.PAUSED},
        AgentLifecycleState.WAITING: {AgentLifecycleState.BUSY, AgentLifecycleState.IDLE, AgentLifecycleState.FAILED, AgentLifecycleState.PAUSED},
        AgentLifecycleState.PAUSED: {AgentLifecycleState.IDLE, AgentLifecycleState.BUSY, AgentLifecycleState.SHUTDOWN, AgentLifecycleState.DISABLED},
        AgentLifecycleState.COMPLETED: {AgentLifecycleState.IDLE, AgentLifecycleState.LOADED},
        AgentLifecycleState.FAILED: {AgentLifecycleState.RESTARTING, AgentLifecycleState.IDLE, AgentLifecycleState.DISABLED, AgentLifecycleState.SHUTDOWN},
        AgentLifecycleState.RESTARTING: {AgentLifecycleState.LOADED, AgentLifecycleState.IDLE, AgentLifecycleState.FAILED},
        AgentLifecycleState.DISABLED: {AgentLifecycleState.REGISTERED, AgentLifecycleState.LOADED, AgentLifecycleState.SHUTDOWN},
        AgentLifecycleState.SHUTDOWN: {AgentLifecycleState.REGISTERED}
    }

    def __init__(self):
        self._states: Dict[str, AgentLifecycleState] = {}

    def get_state(self, agent_id: str) -> AgentLifecycleState:
        return self._states.get(agent_id, AgentLifecycleState.REGISTERED)

    def set_state(self, agent_id: str, new_state: AgentLifecycleState) -> None:
        self._states[agent_id] = new_state

    def can_transition(self, agent_id: str, target_state: AgentLifecycleState) -> bool:
        current = self.get_state(agent_id)
        if current == target_state:
            return True
        allowed = self.VALID_TRANSITIONS.get(current, set())
        return target_state in allowed

    def transition_to(self, agent_id: str, target_state: AgentLifecycleState, reason: str = "") -> AgentLifecycleState:
        current = self.get_state(agent_id)
        if not self.can_transition(agent_id, target_state):
            raise InvalidAgentTransitionError(
                f"Agent '{agent_id}' cannot transition from {current.value} to {target_state.value}. Reason: {reason}"
            )
        self._states[agent_id] = target_state
        return target_state
