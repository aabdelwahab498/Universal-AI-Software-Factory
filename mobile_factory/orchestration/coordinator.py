"""
Agent Communication & Coordination Layer (v1.0.0)
Mediates agent-to-agent communication through the orchestrator using AgentMessage protocols.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.agents.protocol import AgentMessage, AgentRequest, AgentResponse
from mobile_factory.agents.runtime import AgentRuntime


class AgentCoordinator:
    """
    Coordinator: AgentCoordinator

    Purpose:
        Enforces controlled communication channels. Agents never call each other directly;
        all requests, responses, and message broadcasts route through AgentCoordinator.
    """

    def __init__(self, runtime: AgentRuntime) -> None:
        self.runtime = runtime
        self.message_log: List[AgentMessage] = []

    def route_message(self, message: AgentMessage) -> None:
        """Logs and routes an AgentMessage between agents or runtime."""
        self.message_log.append(message)
        self.runtime.memory.conversation.add_message(message)

    def dispatch_request(
        self,
        agent_id: str,
        request: AgentRequest,
        context: Any
    ) -> AgentResponse:
        """Dispatches an AgentRequest to a target agent via AgentRuntime."""
        msg_send = AgentMessage(
            sender="Orchestrator",
            recipient=agent_id,
            message_type="REQUEST",
            content=request.to_dict()
        )
        self.route_message(msg_send)

        response = self.runtime.execute(agent_id, request, context)

        msg_recv = AgentMessage(
            sender=agent_id,
            recipient="Orchestrator",
            message_type="RESPONSE",
            content=response.to_dict()
        )
        self.route_message(msg_recv)

        return response
