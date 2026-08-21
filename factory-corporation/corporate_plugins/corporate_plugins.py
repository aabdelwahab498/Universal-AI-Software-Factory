# factory-corporation/corporate_plugins/corporate_plugins.py
"""Corporate Plugin Platform - Extensible providers for Economy, Simulation, Knowledge & Executives."""

from __future__ import annotations
from typing import Dict, List, Any, Callable, Optional


class CorporatePluginPlatform:
    """Enterprise plugin architecture allowing custom providers across all corporate runtimes."""

    def __init__(self) -> None:
        self._providers: Dict[str, Dict[str, Any]] = {}

    def register_provider(self, provider_type: str, provider_id: str, name: str, instance: Any) -> bool:
        ptype = provider_type.upper()
        if ptype not in self._providers:
            self._providers[ptype] = {}
        self._providers[ptype][provider_id] = {
            "provider_id": provider_id,
            "name": name,
            "instance": instance,
            "enabled": True
        }
        return True

    def get_provider(self, provider_type: str, provider_id: str) -> Optional[Any]:
        ptype = provider_type.upper()
        if ptype in self._providers and provider_id in self._providers[ptype]:
            return self._providers[ptype][provider_id]["instance"]
        return None

    def list_providers(self, provider_type: Optional[str] = None) -> Dict[str, Any]:
        if provider_type:
            return self._providers.get(provider_type.upper(), {})
        return self._providers
