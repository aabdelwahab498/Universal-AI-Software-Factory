# factory-engineering/engineering_os/communication_system.py
"""Engineering Communication System - Internal collaboration platform and artifact-driven threads."""

from __future__ import annotations
import uuid
import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field


@dataclass
class Message:
    message_id: str
    sender_id: str
    sender_role: str
    content: str
    msg_type: str = "DISCUSSION"  # DISCUSSION, DECISION, APPROVAL, MENTION, ESCALATION, ANNOUNCEMENT
    mentions: List[str] = field(default_factory=list)
    timestamp: float = field(default_factory=time.time)


@dataclass
class MessageThread:
    thread_id: str
    title: str
    category: str
    messages: List[Message] = field(default_factory=list)
    status: str = "OPEN"  # OPEN, RESOLVED, ESCALATED
    created_at: float = field(default_factory=time.time)


class EngineeringCommunicationSystem:
    """Internal communication and collaboration service for AI agents and founder."""

    def __init__(self) -> None:
        self._threads: Dict[str, MessageThread] = {}

    def create_thread(self, title: str, category: str = "engineering-discussion") -> MessageThread:
        thread_id = f"thread-{uuid.uuid4().hex[:8]}"
        thread = MessageThread(thread_id=thread_id, title=title, category=category)
        self._threads[thread_id] = thread
        return thread

    def post_message(
        self,
        thread_id: str,
        sender_id: str,
        sender_role: str,
        content: str,
        msg_type: str = "DISCUSSION",
        mentions: Optional[List[str]] = None
    ) -> Optional[Message]:
        thread = self._threads.get(thread_id)
        if not thread:
            return None

        msg_id = f"msg-{uuid.uuid4().hex[:8]}"
        msg = Message(
            message_id=msg_id,
            sender_id=sender_id,
            sender_role=sender_role,
            content=content,
            msg_type=msg_type,
            mentions=mentions or []
        )
        thread.messages.append(msg)
        return msg

    def get_inbox_for_agent(self, agent_id: str) -> List[Dict[str, Any]]:
        inbox: List[Dict[str, Any]] = []
        for thread in self._threads.values():
            for msg in thread.messages:
                if agent_id in msg.mentions:
                    inbox.append({
                        "thread_id": thread.thread_id,
                        "thread_title": thread.title,
                        "message": msg
                    })
        return inbox

    def get_thread(self, thread_id: str) -> Optional[MessageThread]:
        return self._threads.get(thread_id)
