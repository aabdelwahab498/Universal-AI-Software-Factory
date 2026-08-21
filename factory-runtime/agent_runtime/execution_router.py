import datetime
from typing import Dict, Any, Optional
from models.workflow_graph import WorkflowNode
from interfaces.base import BaseAgent
from .agent_registry import AgentRegistry
from .capability_matcher import CapabilityMatcher, MatchResult
from .permission_manager import PermissionManager
from .lifecycle_manager import LifecycleManager, AgentLifecycleState

class ExecutionRouter:
    """
    Decoupled execution routing component used by the Execution Engine.
    Determines optimal agent instance for task nodes without provider dependencies.
    """
    def __init__(
        self,
        registry: AgentRegistry,
        capability_matcher: Optional[CapabilityMatcher] = None,
        permission_manager: Optional[PermissionManager] = None,
        lifecycle_manager: Optional[LifecycleManager] = None
    ):
        self.registry = registry
        self.matcher = capability_matcher or CapabilityMatcher(registry)
        self.permission_manager = permission_manager or PermissionManager()
        self.lifecycle_manager = lifecycle_manager or LifecycleManager()

    async def route_and_execute(
        self,
        node: WorkflowNode,
        context: Dict[str, Any],
        override_agent_instance: Optional[BaseAgent] = None
    ) -> Dict[str, Any]:
        """
        1. Match task to best agent using CapabilityMatcher.
        2. Validate path permissions via PermissionManager.
        3. Validate lifecycle state via LifecycleManager.
        4. Execute agent task and return standardized output payload.
        """
        if override_agent_instance:
            agent_inst = override_agent_instance
            agent_id = agent_inst.agent_name
        else:
            match_res: MatchResult = self.matcher.match_agent(node, context)
            agent_id = match_res.agent_id
            agent_inst = self.registry.get_agent_instance(agent_id)
            if not agent_inst:
                raise RuntimeError(f"Matched agent instance '{agent_id}' not found in registry")

        # Path permission validation
        proj_id = context.get("project_id", "default_project")
        target_path = f"projects/{proj_id}"
        self.permission_manager.validate_path_access(agent_id, target_path, action="write")

        # Lifecycle transition to BUSY
        prev_state = self.lifecycle_manager.get_state(agent_id)
        if self.lifecycle_manager.can_transition(agent_id, AgentLifecycleState.BUSY):
            self.lifecycle_manager.set_state(agent_id, AgentLifecycleState.BUSY)

        try:
            # Execute task via BaseAgent execution contract
            result = await agent_inst.execute({"node_id": node.id, "node_name": node.name, "payload": node.metadata}, context)
            self.lifecycle_manager.set_state(agent_id, AgentLifecycleState.IDLE)
            return result
        except Exception as e:
            self.lifecycle_manager.set_state(agent_id, AgentLifecycleState.FAILED)
            raise e
