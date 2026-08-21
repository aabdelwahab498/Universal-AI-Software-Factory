import time
import uuid
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

@dataclass
class ImprovementRecord:
    improvement_id: str
    target: str
    description: str
    status: str = "PROPOSED"  # PROPOSED, APPROVED, EXECUTED, ROLLED_BACK
    timestamp: float = field(default_factory=time.time)

class ImprovementRegistry:
    """
    Registry tracking all system improvement records and lifecycle states.
    """
    def __init__(self):
        self._improvements: Dict[str, ImprovementRecord] = {}

    def register_improvement(self, target: str, description: str) -> ImprovementRecord:
        imp_id = f"imp_{uuid.uuid4().hex[:8]}"
        rec = ImprovementRecord(improvement_id=imp_id, target=target, description=description)
        self._improvements[imp_id] = rec
        return rec

    def update_status(self, improvement_id: str, status: str) -> bool:
        rec = self._improvements.get(improvement_id)
        if rec:
            rec.status = status
            return True
        return False

    def list_improvements(self) -> List[ImprovementRecord]:
        return list(self._improvements.values())
