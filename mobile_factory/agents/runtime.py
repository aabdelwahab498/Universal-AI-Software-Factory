"""
Agent Runtime Foundation Infrastructure (v1.0.0)
Defines AgentStatus lifecycle states, thread-safe AgentRegistry, AgentLifecycleManager, AgentExecutor, and AgentRuntime facade.
"""

from __future__ import annotations
import threading
from enum import Enum, auto
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional, Type
from mobile_factory.contracts.agent_contract import IMobileAgent
from mobile_factory.agents.context import AgentContext
from mobile_factory.agents.protocol import AgentRequest, AgentResponse
from mobile_factory.agents.memory import AgentMemory
from mobile_factory.core.exceptions import MobileFactoryError


class AgentStatus(Enum):
    """Execution lifecycle status for an AI Agent instance."""
    CREATED = "CREATED"
    INITIALIZED = "INITIALIZED"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class AgentRegistry:
    """Thread-safe registry for registering and discovering IMobileAgent classes and instances."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._agents: Dict[str, IMobileAgent] = {}

    def register_agent(self, agent: IMobileAgent) -> None:
        """Registers an IMobileAgent instance by agent_id."""
        with self._lock:
            self._agents[agent.agent_id] = agent

    def get_agent(self, agent_id: str) -> Optional[IMobileAgent]:
        """Retrieves a registered agent instance by ID."""
        with self._lock:
            return self._agents.get(agent_id)

    def list_agents(self) -> List[str]:
        """Returns list of registered agent IDs."""
        with self._lock:
            return sorted(list(self._agents.keys()))

    def clear(self) -> None:
        """Clears all registered agents."""
        with self._lock:
            self._agents.clear()


class AgentLifecycleManager:
    """Tracks and transitions agent instance status across lifecycle states."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._statuses: Dict[str, AgentStatus] = {}

    def set_status(self, agent_id: str, status: AgentStatus) -> None:
        """Transitions agent status."""
        with self._lock:
            self._statuses[agent_id] = status

    def get_status(self, agent_id: str) -> AgentStatus:
        """Returns current status of an agent (defaults to CREATED)."""
        with self._lock:
            return self._statuses.get(agent_id, AgentStatus.CREATED)


class AgentExecutor:
    """Orchestrates agent task execution lifecycle with context injection and status management."""

    def __init__(
        self,
        lifecycle_manager: Optional[AgentLifecycleManager] = None
    ) -> None:
        self.lifecycle_manager = lifecycle_manager or AgentLifecycleManager()

    def execute_request(
        self,
        agent: IMobileAgent,
        request: AgentRequest,
        context: AgentContext
    ) -> AgentResponse:
        """
        Executes a task request using the target agent while transitioning lifecycle status
        from INITIALIZED -> RUNNING -> COMPLETED (or FAILED).
        """
        agent_id = agent.agent_id
        self.lifecycle_manager.set_status(agent_id, AgentStatus.INITIALIZED)

        try:
            self.lifecycle_manager.set_status(agent_id, AgentStatus.RUNNING)

            task_input = {
                "request_id": request.request_id,
                "action": request.task_action,
                "parameters": request.parameters,
                "project_context": context.project_context.to_dict()
            }

            from mobile_factory.core.context import ExecutionContext
            dummy_core_ctx = ExecutionContext()

            res_dict = agent.execute_task(task_input, dummy_core_ctx)

            self.lifecycle_manager.set_status(agent_id, AgentStatus.COMPLETED)
            context.record_step(request.task_action, res_dict)

            return AgentResponse(
                request_id=request.request_id,
                status="SUCCESS",
                result_payload=res_dict,
                confidence=res_dict.get("confidence", 1.0),
                recommendations=res_dict.get("recommendations", [])
            )

        except Exception as e:
            self.lifecycle_manager.set_status(agent_id, AgentStatus.FAILED)
            return AgentResponse(
                request_id=request.request_id,
                status="FAILED",
                result_payload={"error": str(e)},
                confidence=0.0
            )


class AgentRuntime:
    """Central Agent Runtime facade coordinating registry, lifecycle manager, executor, and shared memory."""

    def __init__(self) -> None:
        self.registry = AgentRegistry()
        self.lifecycle_manager = AgentLifecycleManager()
        self.executor = AgentExecutor(self.lifecycle_manager)
        self.memory = AgentMemory()

    def register_agent(self, agent: IMobileAgent) -> None:
        """Registers an agent instance with the runtime."""
        self.registry.register_agent(agent)
        self.lifecycle_manager.set_status(agent.agent_id, AgentStatus.CREATED)

    def execute(self, agent_id: str, request: AgentRequest, context: AgentContext) -> AgentResponse:
        """Executes a request on a registered agent."""
        agent = self.registry.get_agent(agent_id)
        if not agent:
            raise MobileFactoryError(f"Agent '{agent_id}' is not registered in AgentRuntime.")

        response = self.executor.execute_request(agent, request, context)
        self.memory.execution.record_execution(request.request_id, request.task_action, response.to_dict())
        return response

    def clear(self) -> None:
        """Clears runtime registries and memory."""
        self.registry.clear()
        self.memory.clear()
