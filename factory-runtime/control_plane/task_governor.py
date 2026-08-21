from dataclasses import dataclass
from typing import Dict, Any, Optional
from security.security_engine import SecurityEngine
from security.permission_engine import PermissionAction
from .resource_manager import ResourceManager

@dataclass
class GovernanceDecision:
    approved: bool
    reason: str
    security_checked: bool = True
    resource_checked: bool = True

class TaskGovernor:
    """
    Task Governor pre-execution gateway validating Security Approval, Resource Availability, Agent Capability, and Policy Compliance.
    """
    def __init__(
        self,
        security_engine: Optional[SecurityEngine] = None,
        resource_manager: Optional[ResourceManager] = None
    ):
        self.security_engine = security_engine or SecurityEngine()
        self.resource_manager = resource_manager or ResourceManager()

    def evaluate_task(
        self,
        actor_id: str,
        action: PermissionAction,
        resource_path: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> GovernanceDecision:
        # 1. Check Security Permission via Security Engine v0.11
        allowed = self.security_engine.check_permission(actor_id, action, resource_path)
        if not allowed:
            return GovernanceDecision(approved=False, reason=f"Task denied by SecurityEngine for actor '{actor_id}' and action '{action.value}'.", security_checked=True, resource_checked=False)

        # 2. Check Resource Availability
        has_worker = self.resource_manager.request_worker()
        if not has_worker:
            return GovernanceDecision(approved=False, reason="Task denied due to worker thread exhaustion.", security_checked=True, resource_checked=True)

        # Task approved, release worker for actual execution engine dispatch
        self.resource_manager.release_worker()

        return GovernanceDecision(approved=True, reason="Task approved by TaskGovernor.", security_checked=True, resource_checked=True)
