"""
Feature Manager (v0.17.0)
Feature flag manager enabling/disabling capabilities per plan or tenant.
"""

from typing import Dict, Any, List, Optional


class FeatureManager:
    """
    Manages tenant feature flags and feature availability matrix.
    """

    def __init__(self):
        self.tenant_feature_flags: Dict[str, Dict[str, bool]] = {}

    def is_feature_enabled(self, tenant_id: str, feature_key: str) -> bool:
        """Checks if a feature is enabled for a tenant."""
        tenant_flags = self.tenant_feature_flags.get(tenant_id, {})
        # Default core features to enabled
        return tenant_flags.get(feature_key, True)

    def set_feature_flag(self, tenant_id: str, feature_key: str, enabled: bool):
        """Sets a feature flag override for a tenant."""
        if tenant_id not in self.tenant_feature_flags:
            self.tenant_feature_flags[tenant_id] = {}
        self.tenant_feature_flags[tenant_id][feature_key] = enabled
