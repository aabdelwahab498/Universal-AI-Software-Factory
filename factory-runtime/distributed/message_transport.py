"""
Message Transport (v0.15.0)
RPC and inter-node messaging transport abstraction across cluster nodes.
"""

import time
import uuid
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional, Callable


@dataclass
class MessageEnvelope:
    msg_id: str
    sender_id: str
    recipient_id: str
    action: str
    payload: Dict[str, Any]
    timestamp: float = field(default_factory=time.time)


class MessageTransport:
    """
    Message and event transport bus between leader, gateway, and worker nodes.
    """

    def __init__(self):
        self._handlers: Dict[str, List[Callable[[MessageEnvelope], Dict[str, Any]]]] = {}
        self.message_history: List[MessageEnvelope] = []

    def register_handler(self, action: str, handler: Callable[[MessageEnvelope], Dict[str, Any]]):
        """Registers a handler for a specific transport action."""
        if action not in self._handlers:
            self._handlers[action] = []
        self._handlers[action].append(handler)

    def send_message(self, sender_id: str, recipient_id: str, action: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Sends a message to a recipient node."""
        msg_id = f"MSG-{uuid.uuid4().hex[:6].upper()}"
        env = MessageEnvelope(
            msg_id=msg_id,
            sender_id=sender_id,
            recipient_id=recipient_id,
            action=action,
            payload=payload
        )
        self.message_history.append(env)

        responses = []
        if action in self._handlers:
            for handler in self._handlers[action]:
                try:
                    res = handler(env)
                    responses.append(res)
                except Exception as e:
                    responses.append({"error": str(e), "status": "FAILED"})

        return {
            "msg_id": msg_id,
            "sender_id": sender_id,
            "recipient_id": recipient_id,
            "action": action,
            "delivered": True,
            "responses": responses
        }
