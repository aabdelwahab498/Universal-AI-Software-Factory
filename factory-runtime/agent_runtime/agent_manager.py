import asyncio
import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional

from events.event_bus import (
    EventBus,
    AgentLoaded,
    AgentRegistered,
    AgentStarted,
    AgentStopped,
    AgentFailed,
    AgentBusy,
    AgentIdle,
    AgentHeartbeat,
    AgentRecovered
)
from interfaces.base import BaseAgent
from models.workflow_graph import WorkflowNode

from .agent_registry import AgentRegistry, AgentMetadata
from .capability_matcher import CapabilityMatcher, MatchResult
from .lifecycle_manager import LifecycleManager, AgentLifecycleState
from .permission_manager import PermissionManager, AgentPermissions
from .context_manager import ContextManager, AgentContext
from .session_manager import SessionManager, AgentSession
from .communication_bus import AgentCommunicationBus, AgentMessage, MessageType
from .execution_router import ExecutionRouter
from .agent_loader import AgentLoader

class AgentManager:
    """
    Master Facade for the Agent Runtime Layer (Runtime v0.5.0).
    Coordinates Agent Discovery, Registration, Lifecycle, Permissions, Context,
    Sessions, Communication, Capability Matching, Routing, Telemetry, and Events.
    Strictly Provider-Agnostic.
    """
    def __init__(
        self,
        event_bus: Optional[EventBus] = None,
        workspace_root: Optional[Path] = None
    ):
        self.workspace_root = workspace_root or Path(__file__).resolve().parent.parent.parent
        self.event_bus = event_bus or EventBus()

        self.registry = AgentRegistry(self.workspace_root / "agents")
        self.loader = AgentLoader(self.registry)
        self.matcher = CapabilityMatcher(self.registry)
        self.lifecycle_manager = LifecycleManager()
        self.permission_manager = PermissionManager()
        self.context_manager = ContextManager()
        self.session_manager = SessionManager()
        self.comm_bus = AgentCommunicationBus()

        self.execution_router = ExecutionRouter(
            registry=self.registry,
            capability_matcher=self.matcher,
            permission_manager=self.permission_manager,
            lifecycle_manager=self.lifecycle_manager
        )

        # Initial discovery
        self.discover_agents()

    def discover_agents(self) -> List[AgentMetadata]:
        loaded = self.loader.discover_and_load_all()
        for meta in loaded:
            self.lifecycle_manager.set_state(meta.id, AgentLifecycleState.LOADED)
            self.permission_manager.set_agent_permissions(
                meta.id,
                AgentPermissions.from_dict(meta.permissions)
            )
            # Emit registration / load events synchronously / async as available
            self.event_bus.publish_sync(AgentLoaded(payload=meta.to_dict()))
        return loaded

    def hot_reload(self) -> Dict[str, Any]:
        return self.loader.hot_reload()

    async def execute_task_with_agent(
        self,
        node: WorkflowNode,
        context_dict: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Routes task to best matched agent, manages session & context, and executes task contract.
        """
        # Match Agent
        match_res = self.matcher.match_agent(node, context_dict)
        agent_id = match_res.agent_id
        meta = match_res.metadata

        # Session & Context Management
        session = self.session_manager.start_session(agent_id)
        agent_ctx = self.context_manager.get_or_create_context(
            agent_id,
            project_id=context_dict.get("project_id", "default_project")
        )

        # Emit AgentStarted and AgentBusy events
        await self.event_bus.publish(AgentStarted(payload={"agent_id": agent_id, "session_id": session.session_id}))
        await self.event_bus.publish(AgentBusy(payload={"agent_id": agent_id, "task": node.name}))

        try:
            res = await self.execution_router.route_and_execute(node, context_dict)
            
            self.session_manager.record_task_completion(agent_id, res.get("artifacts", []))
            self.session_manager.end_session(agent_id)

            await self.event_bus.publish(AgentIdle(payload={"agent_id": agent_id}))
            await self.event_bus.publish(AgentStopped(payload={"agent_id": agent_id, "session_id": session.session_id}))
            return res

        except Exception as e:
            self.session_manager.record_task_failure(agent_id, str(e))
            self.session_manager.end_session(agent_id)
            await self.event_bus.publish(AgentFailed(payload={"agent_id": agent_id, "error": str(e)}))
            raise e

    def get_telemetry(self) -> Dict[str, Any]:
        all_agents = self.registry.list_all_agents()
        states = {meta.id: self.lifecycle_manager.get_state(meta.id) for meta in all_agents}

        busy_count = sum(1 for s in states.values() if s == AgentLifecycleState.BUSY)
        idle_count = sum(1 for s in states.values() if s in [AgentLifecycleState.IDLE, AgentLifecycleState.LOADED])
        failed_count = sum(1 for s in states.values() if s == AgentLifecycleState.FAILED)

        return {
            "total_agents": len(all_agents),
            "busy_agents": busy_count,
            "idle_agents": idle_count,
            "failed_agents": failed_count,
            "active_sessions": len(self.session_manager._active_sessions),
            "agent_states": {k: v.value for k, v in states.items()},
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
        }
