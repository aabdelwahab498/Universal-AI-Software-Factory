from enum import Enum
from dataclasses import dataclass
from typing import Dict, Any, List, Optional

class GuardianAction(str, Enum):
    BLOCK = "BLOCK"
    WARN = "WARN"
    QUARANTINE = "QUARANTINE"
    TERMINATE = "TERMINATE"

@dataclass
class GuardianResponse:
    action_taken: GuardianAction
    entity_id: str
    reason: str

class RuntimeGuardian:
    """
    Real-time security guardian monitoring agents, plugins, providers, and execution engine.
    """
    def evaluate_threat(self, entity_id: str, threat_severity: str) -> GuardianResponse:
        if threat_severity == "CRITICAL":
            action = GuardianAction.TERMINATE
        elif threat_severity == "HIGH":
            action = GuardianAction.QUARANTINE
        elif threat_severity == "MEDIUM":
            action = GuardianAction.BLOCK
        else:
            action = GuardianAction.WARN

        return GuardianResponse(
            action_taken=action,
            entity_id=entity_id,
            reason=f"Runtime Guardian enforced '{action.value}' due to '{threat_severity}' severity threat."
        )
