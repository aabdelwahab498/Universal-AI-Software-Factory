"""
Role Manager (v0.17.0)
Role-Based Access Control (RBAC) supporting Owner, Admin, Developer, Architect, Reviewer, and Viewer roles.
"""

from enum import Enum
from typing import Dict, Any, List, Optional


class UserRole(str, Enum):
    OWNER = "OWNER"
    ADMIN = "ADMIN"
    DEVELOPER = "DEVELOPER"
    ARCHITECT = "ARCHITECT"
    REVIEWER = "REVIEWER"
    VIEWER = "VIEWER"


class RoleManager:
    """
    Manages role assignments and permission evaluations.
    """

    def __init__(self):
        self.user_roles: Dict[str, UserRole] = {}

    def assign_role(self, user_email: str, role: UserRole) -> Dict[str, Any]:
        """Assigns a role to a user."""
        self.user_roles[user_email] = role
        return {"user_email": user_email, "role": role.value}

    def get_role(self, user_email: str) -> UserRole:
        """Retrieves assigned role for a user (defaults to VIEWER)."""
        return self.user_roles.get(user_email, UserRole.VIEWER)

    def has_permission(self, user_email: str, required_role: UserRole) -> bool:
        """Evaluates if user role meets or exceeds required role hierarchy."""
        hierarchy = [
            UserRole.VIEWER,
            UserRole.REVIEWER,
            UserRole.DEVELOPER,
            UserRole.ARCHITECT,
            UserRole.ADMIN,
            UserRole.OWNER
        ]
        user_r = self.get_role(user_email)
        return hierarchy.index(user_r) >= hierarchy.index(required_role)
