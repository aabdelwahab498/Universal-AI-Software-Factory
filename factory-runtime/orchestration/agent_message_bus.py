# factory-runtime/orchestration/agent_message_bus.py
"""Agent Communication System - Message Bus & Shared Context Network."""

from __future__ import annotations
import uuid
import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field


@dataclass
class AgentMessage:
    message_id: str
    project_id: str
    sender_role: str
    recipient_role: str  # Role name or "ALL" for broadcast
    topic: str  # CONTEXT, DECISION, ARTIFACT, STATUS, ERROR
    content: Dict[str, Any]
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "message_id": self.message_id,
            "project_id": self.project_id,
            "sender_role": self.sender_role,
            "recipient_role": self.recipient_role,
            "topic": self.topic,
            "content": self.content,
            "timestamp": self.timestamp
        }


class AgentMessageBus:
    """Inter-agent communication hub enabling asynchronous message passing and shared context updates."""

    def __init__(self) -> None:
        self.messages: List[AgentMessage] = []
        self.shared_contexts: Dict[str, Dict[str, Any]] = {}  # project_id -> context dict

    def publish_message(
        self,
        project_id: str,
        sender_role: str,
        recipient_role: str,
        topic: str,
        content: Dict[str, Any]
    ) -> AgentMessage:
        msg_id = f"msg-{uuid.uuid4().hex[:8]}"
        msg = AgentMessage(
            message_id=msg_id,
            project_id=project_id,
            sender_role=sender_role.lower(),
            recipient_role=recipient_role.lower(),
            topic=topic.upper(),
            content=content
        )
        self.messages.append(msg)

        # Update shared context if topic is CONTEXT or DECISION
        if topic.upper() in ("CONTEXT", "DECISION", "ARTIFACT"):
            self.update_shared_context(project_id, {f"{sender_role}:{topic.lower()}": content})

        return msg

    def get_messages_for_role(self, project_id: str, role_name: str) -> List[AgentMessage]:
        role_lower = role_name.lower()
        return [
            m for m in self.messages
            if m.project_id == project_id and m.recipient_role in (role_lower, "all")
        ]

    def update_shared_context(self, project_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
        if project_id not in self.shared_contexts:
            self.shared_contexts[project_id] = {}
        self.shared_contexts[project_id].update(data)
        return self.shared_contexts[project_id]

    def get_shared_context(self, project_id: str) -> Dict[str, Any]:
        return self.shared_contexts.get(project_id, {})
