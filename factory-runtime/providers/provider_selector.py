from enum import Enum
from typing import Dict, Any, List, Optional
from .base_provider import BaseProvider
from .provider_registry import ProviderRegistry
from .provider_health import ProviderHealthMonitor, ProviderHealthState
from .provider_config import ProviderConfig

class SelectionStrategy(str, Enum):
    FASTEST = "FASTEST"
    CHEAPEST = "CHEAPEST"
    HIGHEST_QUALITY = "HIGHEST_QUALITY"
    LOWEST_LATENCY = "LOWEST_LATENCY"
    ROUND_ROBIN = "ROUND_ROBIN"
    FAILOVER = "FAILOVER"
    MANUAL = "MANUAL"
    AUTO = "AUTO"

class ProviderSelector:
    def __init__(self, registry: ProviderRegistry, health_monitor: Optional[ProviderHealthMonitor] = None):
        self.registry = registry
        self.health_monitor = health_monitor or ProviderHealthMonitor()
        self._rr_index = 0

    def select_provider(
        self,
        strategy: SelectionStrategy = SelectionStrategy.AUTO,
        model_requirement: Optional[str] = None,
        manual_provider_id: Optional[str] = None
    ) -> BaseProvider:
        """
        Selects optimal provider driver based on strategy and model requirement.
        """
        if strategy == SelectionStrategy.MANUAL and manual_provider_id:
            provider = self.registry.lookup(manual_provider_id)
            if provider:
                return provider

        providers = self.registry.list_all()
        if not providers:
            # Fallback mock driver if registry empty
            from .drivers.mock_driver import MockDriver
            mock = MockDriver()
            self.registry.register(mock.provider_id, mock)
            return mock

        # Filter candidates by supported model and healthy status
        candidates = []
        for p in providers:
            if model_requirement and not p.supports_model(model_requirement):
                continue
            health = self.health_monitor.get_metrics(p.provider_id)
            if health.state not in [ProviderHealthState.UNAVAILABLE, ProviderHealthState.DISABLED]:
                candidates.append(p)

        if not candidates:
            # Fallback to any registered provider
            return providers[0]

        if strategy in [SelectionStrategy.FASTEST, SelectionStrategy.LOWEST_LATENCY]:
            candidates.sort(key=lambda p: self.health_monitor.get_metrics(p.provider_id).average_latency)
            return candidates[0]

        elif strategy == SelectionStrategy.CHEAPEST:
            # Sort by local/cheapest driver priority
            candidates.sort(key=lambda p: self.registry.get_config(p.provider_id).priority if self.registry.get_config(p.provider_id) else 50, reverse=True)
            return candidates[0]

        elif strategy == SelectionStrategy.HIGHEST_QUALITY:
            # Priority sort for high quality tier (Gemini Pro, GPT-4o, Claude Opus)
            candidates.sort(key=lambda p: self.registry.get_config(p.provider_id).priority if self.registry.get_config(p.provider_id) else 50, reverse=True)
            return candidates[0]

        elif strategy == SelectionStrategy.ROUND_ROBIN:
            p = candidates[self._rr_index % len(candidates)]
            self._rr_index += 1
            return p

        # AUTO / FAILOVER Strategy (Default)
        # Select highest priority healthy candidate
        candidates.sort(
            key=lambda p: (
                100 - self.health_monitor.get_metrics(p.provider_id).error_rate,
                self.registry.get_config(p.provider_id).priority if self.registry.get_config(p.provider_id) else 50
            ),
            reverse=True
        )
        return candidates[0]
