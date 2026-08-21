from enum import Enum
from typing import Dict, Set, Any

class PluginLifecycleState(str, Enum):
    INSTALLED = "INSTALLED"
    LOADED = "LOADED"
    ENABLED = "ENABLED"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    DISABLED = "DISABLED"
    FAILED = "FAILED"
    REMOVED = "REMOVED"
    UPDATING = "UPDATING"
    RESTARTING = "RESTARTING"

class InvalidPluginTransitionError(Exception):
    """Raised when an illegal plugin state transition is attempted."""
    pass

class PluginLifecycleManager:
    VALID_TRANSITIONS: Dict[PluginLifecycleState, Set[PluginLifecycleState]] = {
        PluginLifecycleState.INSTALLED: {PluginLifecycleState.LOADED, PluginLifecycleState.REMOVED, PluginLifecycleState.UPDATING},
        PluginLifecycleState.LOADED: {PluginLifecycleState.ENABLED, PluginLifecycleState.DISABLED, PluginLifecycleState.FAILED, PluginLifecycleState.REMOVED},
        PluginLifecycleState.ENABLED: {PluginLifecycleState.RUNNING, PluginLifecycleState.PAUSED, PluginLifecycleState.DISABLED, PluginLifecycleState.FAILED, PluginLifecycleState.UPDATING},
        PluginLifecycleState.RUNNING: {PluginLifecycleState.PAUSED, PluginLifecycleState.ENABLED, PluginLifecycleState.FAILED, PluginLifecycleState.DISABLED},
        PluginLifecycleState.PAUSED: {PluginLifecycleState.RUNNING, PluginLifecycleState.ENABLED, PluginLifecycleState.DISABLED},
        PluginLifecycleState.DISABLED: {PluginLifecycleState.ENABLED, PluginLifecycleState.REMOVED, PluginLifecycleState.UPDATING},
        PluginLifecycleState.FAILED: {PluginLifecycleState.RESTARTING, PluginLifecycleState.DISABLED, PluginLifecycleState.REMOVED},
        PluginLifecycleState.UPDATING: {PluginLifecycleState.LOADED, PluginLifecycleState.ENABLED, PluginLifecycleState.FAILED},
        PluginLifecycleState.RESTARTING: {PluginLifecycleState.LOADED, PluginLifecycleState.ENABLED, PluginLifecycleState.FAILED},
        PluginLifecycleState.REMOVED: set()
    }

    def __init__(self):
        self._states: Dict[str, PluginLifecycleState] = {}

    def get_state(self, plugin_id: str) -> PluginLifecycleState:
        return self._states.get(plugin_id, PluginLifecycleState.INSTALLED)

    def set_state(self, plugin_id: str, state: PluginLifecycleState) -> None:
        self._states[plugin_id] = state

    def can_transition(self, plugin_id: str, target_state: PluginLifecycleState) -> bool:
        current = self.get_state(plugin_id)
        if current == target_state:
            return True
        allowed = self.VALID_TRANSITIONS.get(current, set())
        return target_state in allowed

    def transition_to(self, plugin_id: str, target_state: PluginLifecycleState, reason: str = "") -> PluginLifecycleState:
        current = self.get_state(plugin_id)
        if not self.can_transition(plugin_id, target_state):
            raise InvalidPluginTransitionError(
                f"Plugin '{plugin_id}' cannot transition from {current.value} to {target_state.value}. Reason: {reason}"
            )
        self._states[plugin_id] = target_state
        return target_state
