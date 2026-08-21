from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

@dataclass
class PolicyEvaluationResult:
    allowed: bool
    policy_name: str
    reason: str

class PolicyEngine:
    """
    Evaluates enterprise security policies and development guardrails.
    """
    def evaluate_action(
        self,
        actor: str,
        action: str,
        resource: str,
        context: Optional[Dict[str, Any]] = None
    ) -> PolicyEvaluationResult:
        ctx = context or {}

        # Rule 1: Production deployments require security approval
        if action == "deploy" and "production" in resource.lower():
            if not ctx.get("security_approval", False):
                return PolicyEvaluationResult(allowed=False, policy_name="ProdDeploymentPolicy", reason="Production deployment requires explicit security approval.")

        # Rule 2: Plugins must be verified before installation
        if action == "install_plugin":
            if not ctx.get("verified_publisher", False):
                return PolicyEvaluationResult(allowed=False, policy_name="PluginVerificationPolicy", reason="Unverified plugins cannot be installed.")

        # Rule 3: Agents cannot modify core configuration directly
        if action == "modify_config" and "agent" in actor.lower():
            return PolicyEvaluationResult(allowed=False, policy_name="AgentConfigPolicy", reason="Agents cannot directly mutate factory configuration.")

        return PolicyEvaluationResult(allowed=True, policy_name="DefaultAllowPolicy", reason="Action complies with all security policies.")
