"""
Organization Manager (v0.17.0)
Manages enterprise organizations, team hierarchies, member ownership, and domain mappings.
"""

from typing import Dict, Any, List, Optional
import time
import uuid


class OrganizationManager:
    """
    Manages organization entities and member associations.
    """

    def __init__(self):
        self.organizations: Dict[str, Dict[str, Any]] = {}

    def create_organization(self, name: str, owner_email: str) -> Dict[str, Any]:
        """Creates an organization entity."""
        org_id = f"ORG-{uuid.uuid4().hex[:6].upper()}"
        record = {
            "org_id": org_id,
            "name": name,
            "owner_email": owner_email,
            "members": [owner_email],
            "teams": [],
            "created_at": time.time()
        }
        self.organizations[org_id] = record
        return record

    def add_member(self, org_id: str, user_email: str) -> bool:
        """Adds a member to an organization."""
        if org_id in self.organizations:
            members = self.organizations[org_id]["members"]
            if user_email not in members:
                members.append(user_email)
            return True
        return False
