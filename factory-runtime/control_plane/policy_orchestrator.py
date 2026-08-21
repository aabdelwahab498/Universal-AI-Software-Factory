from dataclasses import dataclass
from typing import Dict, Any, Optional
from security.security_engine import SecurityEngine
from evolution.evolution_policy import EvolutionPolicy

@dataclass
class PolicyResult:
    allowed: bool
    policy_source: str
    reason: str

class PolicyOrchestrator:
    """
    Centralized policy orchestrator unifying Security policies (v0.11), Evolution policies (v0.12), Execution, and Plugin policies.
    """
    def __init__(
        self,
        security_engine: Optional[SecurityEngine] = None,
        evolution_policy: Optional[EvolutionPolicy] = None
    ):
        self.security_engine = security_engine or SecurityEngine()
        self.evolution_policy = evolution_policy or EvolutionPolicy()

    def evaluate_unified_policy(
        self,
        actor: str,
        action: str,
        resource: str,
        context: Optional[Dict[str, Any]] = None
    ) -> PolicyResult:
        # 1. Security policy check
        sec_res = self.security_engine.evaluate_policy(actor, action, resource, context)
        if not sec_res.allowed:
            return PolicyResult(allowed=False, policy_source="SecurityEngine", reason=sec_res.reason)

        # 2. Evolution policy check
        evo_res = self.evolution_policy.check_improvement(resource, action, context)
        if not evo_res.allowed:
            return PolicyResult(allowed=False, policy_source="EvolutionPolicy", reason=evo_res.reason)

        return PolicyResult(allowed=True, policy_source="UnifiedPolicyOrchestrator", reason="Action complies with all system policies.")
