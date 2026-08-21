"""
Mobile Factory Capability Registry (v1.0.0)
Provides feature flag and runtime capability management for factory engines.
"""

from __future__ import annotations
import threading
from typing import Dict, Any, List, Set


class CapabilityRegistry:
    """Thread-safe registry for querying and toggling Mobile Factory capabilities and feature flags."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._capabilities: Set[str] = {
            "CLEAN_ARCHITECTURE",
            "FEATURE_BASED_ARCHITECTURE",
            "RIVERPOD_STATE",
            "BLOC_STATE",
            "DIO_NETWORKING",
            "GOROUTER_NAVIGATION",
            "OWASP_SECURITY_AUDIT",
            "FASTLANE_DEPLOYMENT"
        }
        self._metadata: Dict[str, Dict[str, Any]] = {}

    def enable_capability(self, name: str, metadata: Dict[str, Any] = None) -> None:
        """Enables a capability feature flag."""
        with self._lock:
            self._capabilities.add(name.upper())
            if metadata:
                self._metadata[name.upper()] = metadata

    def disable_capability(self, name: str) -> None:
        """Disables a capability feature flag."""
        with self._lock:
            self._capabilities.discard(name.upper())
            self._metadata.pop(name.upper(), None)

    def has_capability(self, name: str) -> bool:
        """Checks if a capability is enabled."""
        with self._lock:
            return name.upper() in self._capabilities

    def get_all_capabilities(self) -> List[str]:
        """Returns sorted list of all active capabilities."""
        with self._lock:
            return sorted(list(self._capabilities))
