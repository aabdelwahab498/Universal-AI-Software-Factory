from typing import Dict, Any, List, Optional
from .base_provider import BaseProvider
from .provider_config import ProviderConfig

class ProviderRegistry:
    def __init__(self):
        self._providers: Dict[str, BaseProvider] = {}
        self._configs: Dict[str, ProviderConfig] = {}

    def register(self, provider_id: str, provider_instance: BaseProvider, config: Optional[ProviderConfig] = None) -> None:
        self._providers[provider_id] = provider_instance
        if config:
            self._configs[provider_id] = config
        else:
            self._configs[provider_id] = ProviderConfig(provider_id=provider_id)

    def unregister(self, provider_id: str) -> bool:
        p_removed = self._providers.pop(provider_id, None)
        c_removed = self._configs.pop(provider_id, None)
        return p_removed is not None or c_removed is not None

    def lookup(self, provider_id: str) -> Optional[BaseProvider]:
        return self._providers.get(provider_id)

    def get_config(self, provider_id: str) -> Optional[ProviderConfig]:
        return self._configs.get(provider_id)

    def list_providers(self) -> List[str]:
        return list(self._providers.keys())

    def list_all(self) -> List[BaseProvider]:
        return list(self._providers.values())

    def discover(self, factory_func=None) -> List[str]:
        """Discovers registered providers or re-runs factory initialization."""
        return self.list_providers()

    def reload(self) -> None:
        """Reloads configs and re-initializes provider instances."""
        for p_id, p_inst in self._providers.items():
            cfg = self._configs.get(p_id)
            if cfg:
                p_inst.config = cfg.to_dict()
