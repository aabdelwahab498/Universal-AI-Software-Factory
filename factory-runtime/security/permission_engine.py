from enum import Enum
from typing import Dict, Any, List, Optional
from .access_control import AccessControl, SecurityRole

class PermissionAction(str, Enum):
    READ = "read"
    WRITE = "write"
    EXECUTE = "execute"
    DEPLOY = "deploy"
    INSTALL = "install"
    MODIFY_CONFIG = "modify_config"
    ACCESS_SECRET = "access_secret"

class PermissionEngine:
    """
    Evaluates fine-grained permission checks for path, project, agent, and plugin actions.
    """
    def __init__(self, access_control: Optional[AccessControl] = None):
        self.access_control = access_control or AccessControl()

    def check_permission(
        self,
        identity_id: str,
        action: PermissionAction,
        resource_path: Optional[str] = None
    ) -> bool:
        effective = self.access_control.get_effective_permissions(identity_id)
        if "*" in effective:
            return True
        if action.value in effective:
            # Sensitive path policy check
            if resource_path and "production" in resource_path and action in [PermissionAction.DEPLOY, PermissionAction.MODIFY_CONFIG]:
                roles = self.access_control.get_roles(identity_id)
                return SecurityRole.SYSTEM_ADMIN in roles or SecurityRole.SECURITY in roles
            return True
        return False
