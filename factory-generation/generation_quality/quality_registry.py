"""
Quality Adapter Registry (v0.19.1)
Registry for registering, resolving, and managing stack-specific quality adapters deterministically.
"""

from typing import Dict, Any, List, Optional
from .base_adapter import BaseStackQualityAdapter


class QualityAdapterRegistry:
    """
    Registry for resolution of stack-specific quality verification adapters.
    """

    def __init__(self):
        self._adapters: List[BaseStackQualityAdapter] = []
        self._name_map: Dict[str, BaseStackQualityAdapter] = {}

    def register(self, adapter: BaseStackQualityAdapter, override: bool = False) -> None:
        """
        Registers a stack quality adapter.
        Rejects duplicate registration of adapters with the same name unless override=True.
        """
        name = adapter.adapter_name
        if name in self._name_map and not override:
            raise ValueError(f"Quality adapter '{name}' is already registered.")

        if name in self._name_map and override:
            self._adapters = [a for a in self._adapters if a.adapter_name != name]

        self._adapters.append(adapter)
        self._name_map[name] = adapter

    def resolve(self, context: Any) -> Optional[BaseStackQualityAdapter]:
        """
        Deterministically resolves the first matching adapter for a given GenerationContext.
        Returns None if no supported adapter is found.
        """
        if context is None:
            return None

        for adapter in self._adapters:
            if adapter.supports(context):
                return adapter

        return None

    def list_adapters(self) -> List[str]:
        """Returns names of all registered adapters in registration order."""
        return [a.adapter_name for a in self._adapters]

    def clear(self) -> None:
        """Clears all registered adapters."""
        self._adapters.clear()
        self._name_map.clear()
