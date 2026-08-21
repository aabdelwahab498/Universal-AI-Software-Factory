"""
Tenant Router (v0.17.0)
Request routing based on tenant ID headers and subdomain context.
"""

from typing import Dict, Any, List, Optional


class TenantRouter:
    """
    Extracts and validates tenant context from incoming HTTP headers or hostname subdomains.
    """

    def resolve_tenant(self, hostname: str, headers: Dict[str, str]) -> Optional[str]:
        """Resolves tenant ID from X-Tenant-ID header or subdomain."""
        if "X-Tenant-ID" in headers:
            return headers["X-Tenant-ID"]

        # Parse subdomain e.g. acme.aifactory.io
        parts = hostname.split(".")
        if len(parts) >= 3:
            return f"TNT-{parts[0].upper()}"

        return "TNT-DEFAULT"
