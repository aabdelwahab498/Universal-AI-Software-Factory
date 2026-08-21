"""
Workspace Tenant Manager (v0.17.0)
Connects factory workspace sessions (v0.14) to specific tenant accounts and enforces workspace boundaries.
"""

from typing import Dict, Any, List, Optional


class WorkspaceTenantManager:
    """
    Manages tenant-scoped workspace assignments.
    """

    def __init__(self):
        self.tenant_workspaces: Dict[str, List[str]] = {}

    def bind_workspace_to_tenant(self, tenant_id: str, workspace_name: str) -> Dict[str, Any]:
        """Binds a workspace session to a tenant ID."""
        if tenant_id not in self.tenant_workspaces:
            self.tenant_workspaces[tenant_id] = []

        if workspace_name not in self.tenant_workspaces[tenant_id]:
            self.tenant_workspaces[tenant_id].append(workspace_name)

        return {
            "tenant_id": tenant_id,
            "workspace_name": workspace_name,
            "status": "BOUND"
        }

    def get_tenant_workspaces(self, tenant_id: str) -> List[str]:
        """Returns all workspaces associated with a tenant."""
        return self.tenant_workspaces.get(tenant_id, [])
