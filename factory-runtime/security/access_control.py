from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, Any, List, Set, Optional

class SecurityRole(str, Enum):
    SYSTEM_ADMIN = "SYSTEM_ADMIN"
    ARCHITECT = "ARCHITECT"
    DEVELOPER = "DEVELOPER"
    QA = "QA"
    SECURITY = "SECURITY"
    AGENT = "AGENT"
    PLUGIN = "PLUGIN"

class AccessControl:
    """
    Manages RBAC/ABAC role assignments and resource policy definitions.
    """
    DEFAULT_ROLE_PERMISSIONS = {
        SecurityRole.SYSTEM_ADMIN: {"*"},
        SecurityRole.SECURITY: {"read", "write", "execute", "deploy", "install", "modify_config", "access_secret"},
        SecurityRole.ARCHITECT: {"read", "write", "execute", "deploy"},
        SecurityRole.DEVELOPER: {"read", "write", "execute"},
        SecurityRole.QA: {"read", "execute"},
        SecurityRole.AGENT: {"read", "write", "execute"},
        SecurityRole.PLUGIN: {"read", "execute"}
    }

    def __init__(self):
        self._identity_roles: Dict[str, Set[SecurityRole]] = {}

    def assign_role(self, identity_id: str, role: SecurityRole) -> None:
        if identity_id not in self._identity_roles:
            self._identity_roles[identity_id] = set()
        self._identity_roles[identity_id].add(role)

    def get_roles(self, identity_id: str) -> Set[SecurityRole]:
        return self._identity_roles.get(identity_id, set())

    def get_effective_permissions(self, identity_id: str) -> Set[str]:
        roles = self.get_roles(identity_id)
        perms: Set[str] = set()
        for r in roles:
            p_set = self.DEFAULT_ROLE_PERMISSIONS.get(r, set())
            perms.update(p_set)
        return perms
