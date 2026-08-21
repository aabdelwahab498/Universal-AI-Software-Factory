import uuid
import datetime
from enum import Enum
from dataclasses import dataclass, field, asdict
from typing import Dict, Any, List, Callable, Optional, Set

class MessageType(str, Enum):
    REQUEST = "REQUEST"
    RESPONSE = "RESPONSE"
    BROADCAST = "BROADCAST"
    EVENT = "EVENT"
    NOTIFICATION = "NOTIFICATION"
    HEARTBEAT = "HEARTBEAT"

@dataclass
class AgentMessage:
    message_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    sender_id: str = "orchestrator"
    receiver_id: str = "*"  # "*" means broadcast
    msg_type: MessageType = MessageType.NOTIFICATION
    payload: Dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.datetime.now(datetime.timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "message_id": self.message_id,
            "sender_id": self.sender_id,
            "receiver_id": self.receiver_id,
            "msg_type": self.msg_type.value if isinstance(self.msg_type, MessageType) else self.msg_type,
            "payload": self.payload,
            "timestamp": self.timestamp
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AgentMessage":
        t_raw = data.get("msg_type", MessageType.NOTIFICATION.value)
        try:
            t_enum = MessageType(t_raw)
        except ValueError:
            t_enum = MessageType.NOTIFICATION

        return cls(
            message_id=data.get("message_id", str(uuid.uuid4())),
            sender_id=data.get("sender_id", "orchestrator"),
            receiver_id=data.get("receiver_id", "*"),
            msg_type=t_enum,
            payload=data.get("payload", {}),
            timestamp=data.get("timestamp", datetime.datetime.now(datetime.timezone.utc).isoformat())
        )


class AgentCommunicationBus:
    """
    Decoupled messaging bus for agent-to-agent and runtime-to-agent communication.
    Ensures zero direct class or instance references between agents.
    """
    def __init__(self):
        self._subscribers: Dict[str, Set[Callable[[AgentMessage], None]]] = {}
        self._message_history: List[AgentMessage] = []

    def subscribe(self, agent_id: str, handler: Callable[[AgentMessage], None]) -> None:
        if agent_id not in self._subscribers:
            self._subscribers[agent_id] = set()
        self._subscribers[agent_id].add(handler)

    def unsubscribe(self, agent_id: str, handler: Callable[[AgentMessage], None]) -> None:
        if agent_id in self._subscribers:
            self._subscribers[agent_id].discard(handler)

    def publish(self, message: AgentMessage) -> None:
        self._message_history.append(message)

        if message.receiver_id == "*":
            # Broadcast to all registered subscribers
            for handlers in self._subscribers.values():
                for h in handlers:
                    h(message)
        else:
            # Direct target message
            handlers = self._subscribers.get(message.receiver_id, set())
            for h in handlers:
                h(message)

    def get_history(self, limit: int = 50) -> List[AgentMessage]:
        return self._message_history[-limit:]
