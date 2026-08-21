from dataclasses import dataclass
from typing import Dict, Any, Optional

@dataclass
class PolicyCheckResult:
    allowed: bool
    reason: str

class EvolutionPolicy:
    """
    Enforces security and governance policies for self-improvement actions.
    """
    def check_improvement(self, target: str, action: str, context: Optional[Dict[str, Any]] = None) -> PolicyCheckResult:
        ctx = context or {}

        # Rule 1: No automatic production changes
        if "production" in target.lower():
            if not ctx.get("human_approval", False):
                return PolicyCheckResult(allowed=False, reason="Evolution Engine cannot automatically modify production environments.")

        # Rule 2: Architecture changes require SecurityEngine approval
        if "architecture" in target.lower():
            if not ctx.get("security_approval", False):
                return PolicyCheckResult(allowed=False, reason="Architecture evolution requires explicit SecurityEngine approval.")

        return PolicyCheckResult(allowed=True, reason="Improvement passes evolution policy guardrails.")
