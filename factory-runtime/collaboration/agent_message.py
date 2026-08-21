import time
import uuid
from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, Any, Optional

class MessageType(str, Enum):
    REQUEST = "REQUEST"
    RESPONSE = "RESPONSE"
    COMMAND = "COMMAND"
    EVENT = "EVENT"
    REVIEW = "REVIEW"
    APPROVAL = "APPROVAL"
    REJECTION = "REJECTION"
    ESCALATION = "ESCALATION"

class MessagePriority(str, Enum):
    LOW = "LOW"
    NORMAL = "NORMAL"
    HIGH = "HIGH"
    URGENT = "URGENT"
    CRITICAL = "CRITICAL"

@dataclass
class AgentMessage:
    id: str = field(default_factory=lambda: f"msg_{uuid.uuid4().hex[:8]}")
    sender: str = ""
    receiver: str = ""  # Specific agent ID or '*' for broadcast
    message_type: MessageType = MessageType.REQUEST
    priority: MessagePriority = MessagePriority.NORMAL
    timestamp: float = field(default_factory=time.time)
    payload: Dict[str, Any] = field(default_factory=dict)
    context: Dict[str, Any] = field(default_factory=dict)
    conversation_id: str = field(default_factory=lambda: f"conv_{uuid.uuid4().hex[:8]}")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "sender": self.sender,
            "receiver": self.receiver,
            "message_type": self.message_type.value if isinstance(self.message_type, MessageType) else self.message_type,
            "priority": self.priority.value if isinstance(self.priority, MessagePriority) else self.priority,
            "timestamp": self.timestamp,
            "payload": self.payload,
            "context": self.context,
            "conversation_id": self.conversation_id
        }
