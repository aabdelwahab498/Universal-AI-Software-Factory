import time
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from .agent_presence import AgentPresence, PresenceState

@dataclass
class HeartbeatStatus:
    agent_id: str
    last_ping: float
    last_pong: float
    consecutive_failures: int = 0
    latency_ms: float = 0.0

class HeartbeatManager:
    """
    Monitors agent health, ping/pong timeouts, and updates agent presence state.
    """
    def __init__(self, presence: Optional[AgentPresence] = None, timeout_seconds: float = 10.0):
        self.presence = presence or AgentPresence()
        self.timeout_seconds = timeout_seconds
        self._statuses: Dict[str, HeartbeatStatus] = {}

    def record_ping(self, agent_id: str) -> float:
        now = time.time()
        if agent_id not in self._statuses:
            self._statuses[agent_id] = HeartbeatStatus(agent_id=agent_id, last_ping=now, last_pong=now)
        else:
            self._statuses[agent_id].last_ping = now
        return now

    def record_pong(self, agent_id: str) -> None:
        now = time.time()
        st = self._statuses.get(agent_id)
        if st:
            st.latency_ms = (now - st.last_ping) * 1000
            st.last_pong = now
            st.consecutive_failures = 0
            self.presence.update_presence(agent_id, PresenceState.ONLINE)

    def check_health(self, agent_id: str) -> PresenceState:
        st = self._statuses.get(agent_id)
        if not st:
            return PresenceState.OFFLINE

        elapsed = time.time() - st.last_pong
        if elapsed > self.timeout_seconds:
            st.consecutive_failures += 1
            self.presence.update_presence(agent_id, PresenceState.FAILED)
            return PresenceState.FAILED
        return PresenceState.ONLINE
