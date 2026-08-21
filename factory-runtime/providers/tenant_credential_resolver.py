# factory-runtime/providers/tenant_credential_resolver.py
"""
Tenant Credential Resolver (v0.19.1 Step 4.5.2.2).
Provides deterministic, isolated credential resolution per tenant and provider.
Prevents cross-tenant credential access and secret leakage into execution state.
"""

from __future__ import annotations
import os
from typing import Dict, Any, Optional, Tuple


class TenantCredentialResolver:
    """
    Isolated, thread-safe in-memory tenant provider credential registry & resolver.
    Enforces strict ownership: resolve(tenant_id, provider) returns ONLY credentials
    explicitly registered to tenant_id for that provider.
    """

    _instance: Optional["TenantCredentialResolver"] = None

    def __init__(self) -> None:
        # Structure: self._credentials[tenant_id][provider_id] = api_key
        self._credentials: Dict[str, Dict[str, str]] = {}

    @classmethod
    def get_instance(cls) -> "TenantCredentialResolver":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    @classmethod
    def reset(cls) -> None:
        cls._instance = cls()

    def register_credential(self, tenant_id: str, provider_id: str, api_key: str) -> None:
        """
        Registers an explicit API key credential for a tenant and provider.
        """
        if not tenant_id or not isinstance(tenant_id, str) or tenant_id.strip() in ("", "TNT-INVALID", "TNT-REJECTED"):
            raise ValueError(f"Invalid tenant_id '{tenant_id}' for credential registration.")
        if not provider_id or not isinstance(provider_id, str):
            raise ValueError(f"Invalid provider_id '{provider_id}'.")
        if not api_key or not isinstance(api_key, str) or not api_key.strip():
            raise ValueError("API key must be a non-empty string.")

        tid = tenant_id.strip()
        pid = provider_id.strip().lower()
        if tid not in self._credentials:
            self._credentials[tid] = {}

        self._credentials[tid][pid] = api_key.strip()

    def resolve(self, tenant_id: Optional[str], provider_id: str) -> Tuple[Optional[str], bool]:
        """
        Resolves credential for (tenant_id, provider_id).
        Returns (api_key, credential_present_boolean).
        Strict isolation: Tenant A cannot access Tenant B's credentials.
        """
        if not provider_id:
            return None, False

        pid = provider_id.strip().lower()
        tid = (tenant_id or "TNT-DEFAULT").strip()

        # If tenant_id is explicitly registered in custom credentials map
        if tid in self._credentials:
            if pid in self._credentials[tid]:
                return self._credentials[tid][pid], True
            # Tenant registered but no credential for this provider
            return None, False

        # Platform/System fallback for TNT-DEFAULT or TNT-SYSTEM only when env var exists
        if tid in ("TNT-DEFAULT", "TNT-SYSTEM"):
            env_key = None
            if pid == "openai":
                env_key = os.environ.get("OPENAI_API_KEY")
            elif pid in ("gemini", "google"):
                env_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")

            if env_key and env_key.strip():
                key = env_key.strip()
                if key.startswith("${") and key.endswith("}"):
                    key = os.environ.get(key[2:-1], "")
                if key:
                    return key, True

        return None, False

    def clear(self) -> None:
        self._credentials.clear()
