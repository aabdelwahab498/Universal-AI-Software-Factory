import time
import uuid
from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

class IdentityType(str, Enum):
    HUMAN = "HUMAN"
    AGENT = "AGENT"
    SYSTEM = "SYSTEM"
    PLUGIN = "PLUGIN"
    SERVICE = "SERVICE"

@dataclass
class IdentityRecord:
    identity_id: str
    name: str
    identity_type: IdentityType
    created_at: float = field(default_factory=time.time)
    attributes: Dict[str, Any] = field(default_factory=dict)

class IdentityManager:
    """
    Manages identity registration, verification, and attribute lookup across users, agents, plugins, and services.
    """
    def __init__(self):
        self._identities: Dict[str, IdentityRecord] = {}

    def register_identity(
        self,
        name: str,
        identity_type: IdentityType,
        attributes: Optional[Dict[str, Any]] = None,
        custom_id: Optional[str] = None
    ) -> IdentityRecord:
        iid = custom_id or f"id_{uuid.uuid4().hex[:8]}"
        rec = IdentityRecord(
            identity_id=iid,
            name=name,
            identity_type=identity_type,
            attributes=attributes or {}
        )
        self._identities[iid] = rec
        return rec

    def get_identity(self, identity_id: str) -> Optional[IdentityRecord]:
        return self._identities.get(identity_id)

    def list_identities(self, identity_type: Optional[IdentityType] = None) -> List[IdentityRecord]:
        if identity_type:
            return [r for r in self._identities.values() if r.identity_type == identity_type]
        return list(self._identities.values())
