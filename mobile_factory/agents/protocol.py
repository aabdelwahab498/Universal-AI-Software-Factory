"""
Agent Communication Protocol (v1.0.0)
Defines messaging, request, and response payloads for Agent-to-Runtime and inter-agent communication.
"""

from __future__ import annotations
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional


@dataclass
class AgentMessage:
    """Represents a message passed between an agent and runtime or between agents."""
    sender: str
    recipient: str
    message_type: str  # REQUEST, RESPONSE, BROADCAST, DIAGNOSTIC
    content: Dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    message_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        """Serializes message to dictionary."""
        return {
            "message_id": self.message_id,
            "sender": self.sender,
            "recipient": self.recipient,
            "message_type": self.message_type,
            "content": self.content,
            "timestamp": self.timestamp
        }


@dataclass
class AgentRequest:
    """Represents a structured task execution request sent to an agent."""
    task_action: str
    parameters: Dict[str, Any] = field(default_factory=dict)
    request_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Serializes request to dictionary."""
        return {
            "request_id": self.request_id,
            "task_action": self.task_action,
            "parameters": self.parameters,
            "timestamp": self.timestamp
        }


@dataclass
class AgentResponse:
    """Represents a structured result response returned by an agent after task execution."""
    request_id: str
    status: str  # SUCCESS, FAILED, PARTIAL
    result_payload: Dict[str, Any] = field(default_factory=dict)
    confidence: float = 1.0
    recommendations: List[str] = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Serializes response to dictionary."""
        return {
            "request_id": self.request_id,
            "status": self.status,
            "result_payload": self.result_payload,
            "confidence": self.confidence,
            "recommendations": self.recommendations,
            "timestamp": self.timestamp
        }
