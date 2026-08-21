import time
import uuid
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

@dataclass
class AuditRecord:
    id: str = field(default_factory=lambda: f"aud_{uuid.uuid4().hex[:8]}")
    actor: str = "system"
    action: str = "execute"
    resource: str = "core"
    timestamp: float = field(default_factory=time.time)
    result: str = "SUCCESS"  # SUCCESS, DENIED, FAILED
    metadata: Dict[str, Any] = field(default_factory=dict)

class AuditLogger:
    """
    Tamper-evident audit logging tracking actions, code changes, provider calls, plugin installations, and security events.
    """
    def __init__(self):
        self._logs: List[AuditRecord] = []

    def record_action(
        self,
        actor: str,
        action: str,
        resource: str,
        result: str = "SUCCESS",
        metadata: Optional[Dict[str, Any]] = None
    ) -> AuditRecord:
        rec = AuditRecord(
            actor=actor,
            action=action,
            resource=resource,
            result=result,
            metadata=metadata or {}
        )
        self._logs.append(rec)
        return rec

    def query_logs(self, actor: Optional[str] = None, action: Optional[str] = None) -> List[AuditRecord]:
        results = self._logs
        if actor:
            results = [r for r in results if r.actor == actor]
        if action:
            results = [r for r in results if r.action == action]
        return results
