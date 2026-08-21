import time
from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

class PresenceState(str, Enum):
    ONLINE = "ONLINE"
    BUSY = "BUSY"
    WAITING = "WAITING"
    OFFLINE = "OFFLINE"
    FAILED = "FAILED"

@dataclass
class AgentPresenceRecord:
    agent_id: str
    state: PresenceState = PresenceState.OFFLINE
    current_task: Optional[str] = None
    last_seen: float = field(default_factory=time.time)
    location: str = "local_runtime"

class AgentPresence:
    """
    Real-time agent online presence and activity tracker.
    """
    def __init__(self):
        self._presence: Dict[str, AgentPresenceRecord] = {}

    def update_presence(
        self,
        agent_id: str,
        state: PresenceState,
        current_task: Optional[str] = None,
        location: str = "local_runtime"
    ) -> AgentPresenceRecord:
        rec = AgentPresenceRecord(
            agent_id=agent_id,
            state=state,
            current_task=current_task,
            last_seen=time.time(),
            location=location
        )
        self._presence[agent_id] = rec
        return rec

    def get_presence(self, agent_id: str) -> AgentPresenceRecord:
        if agent_id not in self._presence:
            self._presence[agent_id] = AgentPresenceRecord(agent_id=agent_id, state=PresenceState.OFFLINE)
        return self._presence[agent_id]

    def list_online_agents(self) -> List[str]:
        return [
            a for a, rec in self._presence.items()
            if rec.state in [PresenceState.ONLINE, PresenceState.BUSY, PresenceState.WAITING]
        ]
