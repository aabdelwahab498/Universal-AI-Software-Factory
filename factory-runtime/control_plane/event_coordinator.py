import time
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional, Callable
from events.event_bus import EventBus, BaseEvent

@dataclass
class EventEnvelope:
    event_name: str
    payload: Dict[str, Any]
    timestamp: float = field(default_factory=time.time)

class EventCoordinator:
    """
    Global event coordinator aggregating events across all 10 runtime engines into a unified event timeline.
    """
    def __init__(self, event_bus: Optional[EventBus] = None):
        self.event_bus = event_bus or EventBus()
        self._timeline: List[EventEnvelope] = []

    def record_event(self, event_name: str, payload: Dict[str, Any]) -> EventEnvelope:
        env = EventEnvelope(event_name=event_name, payload=payload)
        self._timeline.append(env)
        return env

    def get_timeline(self, event_name_filter: Optional[str] = None) -> List[EventEnvelope]:
        if event_name_filter:
            return [e for e in self._timeline if e.event_name == event_name_filter]
        return list(self._timeline)
