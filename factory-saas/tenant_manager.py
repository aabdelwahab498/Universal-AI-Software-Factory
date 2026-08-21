"""
Tenant Manager (v0.17.0)
Multi-tenant isolation engine tracking tenant IDs, organizations, users, projects, agents,
workspaces, artifacts, usage metrics, and billing state.
"""

from enum import Enum
from typing import Dict, Any, List, Optional
import time
import uuid


class TenantIsolationMode(str, Enum):
    SINGLE_TENANT = "SINGLE_TENANT"
    MULTI_TENANT = "MULTI_TENANT"
    ENTERPRISE_ISOLATED = "ENTERPRISE_ISOLATED"


class TenantManager:
    """
    Manages tenant lifecycle, metadata, and isolation boundaries.
    """

    def __init__(self):
        self.tenants: Dict[str, Dict[str, Any]] = {}

    def create_tenant(
        self,
        organization_name: str,
        isolation_mode: TenantIsolationMode = TenantIsolationMode.MULTI_TENANT,
        admin_email: str = "admin@org.com"
    ) -> Dict[str, Any]:
        """Creates a new tenant record."""
        tenant_id = f"TNT-{uuid.uuid4().hex[:6].upper()}"
        record = {
            "tenant_id": tenant_id,
            "organization": organization_name,
            "isolation_mode": isolation_mode.value,
            "admin_email": admin_email,
            "users": [admin_email],
            "projects": [],
            "agents": [],
            "workspaces": [],
            "artifacts": [],
            "status": "ACTIVE",
            "created_at": time.time()
        }
        self.tenants[tenant_id] = record
        return record

    def get_tenant(self, tenant_id: str) -> Optional[Dict[str, Any]]:
        """Retrieves tenant record by ID."""
        return self.tenants.get(tenant_id)

    def list_tenants(self) -> List[Dict[str, Any]]:
        """Lists all registered tenants."""
        return list(self.tenants.values())
