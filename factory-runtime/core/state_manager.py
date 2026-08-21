import datetime
from typing import Optional, Set
from models.execution import ExecutionStatus
from core.context import RuntimeContext
from events.event_bus import EventBus, BaseEvent

class InvalidStateTransitionError(Exception):
    pass

class RuntimeStateManager:
    # Allowed transitions matrix
    VALID_TRANSITIONS = {
        ExecutionStatus.INITIALIZING: {ExecutionStatus.PLANNING, ExecutionStatus.READY, ExecutionStatus.RUNNING, ExecutionStatus.FAILED, ExecutionStatus.CANCELLED},
        ExecutionStatus.PLANNING: {ExecutionStatus.READY, ExecutionStatus.EXECUTING, ExecutionStatus.RUNNING, ExecutionStatus.FAILED, ExecutionStatus.CANCELLED},
        ExecutionStatus.READY: {ExecutionStatus.EXECUTING, ExecutionStatus.RUNNING, ExecutionStatus.PAUSED, ExecutionStatus.CANCELLED},
        ExecutionStatus.EXECUTING: {ExecutionStatus.WAITING, ExecutionStatus.PAUSED, ExecutionStatus.COMPLETED, ExecutionStatus.FAILED, ExecutionStatus.CANCELLED},
        ExecutionStatus.RUNNING: {ExecutionStatus.EXECUTING, ExecutionStatus.WAITING, ExecutionStatus.PAUSED, ExecutionStatus.COMPLETED, ExecutionStatus.FAILED, ExecutionStatus.CANCELLED},
        ExecutionStatus.WAITING: {ExecutionStatus.EXECUTING, ExecutionStatus.RUNNING, ExecutionStatus.PAUSED, ExecutionStatus.CANCELLED, ExecutionStatus.FAILED},
        ExecutionStatus.PAUSED: {ExecutionStatus.EXECUTING, ExecutionStatus.RUNNING, ExecutionStatus.CANCELLED},
        ExecutionStatus.COMPLETED: {ExecutionStatus.READY, ExecutionStatus.EXECUTING, ExecutionStatus.RUNNING},
        ExecutionStatus.FAILED: {ExecutionStatus.EXECUTING, ExecutionStatus.RUNNING, ExecutionStatus.READY},
        ExecutionStatus.CANCELLED: set()
    }

    def __init__(self, context: RuntimeContext, event_bus: Optional[EventBus] = None):
        self.context = context
        self.event_bus = event_bus

    @property
    def current_state(self) -> ExecutionStatus:
        return self.context.execution_state

    def can_transition_to(self, target_state: ExecutionStatus) -> bool:
        allowed = self.VALID_TRANSITIONS.get(self.current_state, set())
        return target_state in allowed

    async def transition_to(self, target_state: ExecutionStatus, reason: Optional[str] = None) -> bool:
        if not self.can_transition_to(target_state):
            raise InvalidStateTransitionError(
                f"Cannot transition from {self.current_state.value} to {target_state.value}"
            )
        
        old_state = self.current_state
        self.context.execution_state = target_state
        self.context.touch()

        if reason:
            self.context.metadata["state_transition_reason"] = reason

        if self.event_bus:
            await self.event_bus.publish(BaseEvent(
                name="StateChanged",
                payload={
                    "execution_id": self.context.execution_id,
                    "old_state": old_state.value,
                    "new_state": target_state.value,
                    "reason": reason or ""
                }
            ))

        return True
