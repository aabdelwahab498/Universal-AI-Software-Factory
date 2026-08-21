import datetime
from typing import Dict, Any, List, Optional
from interfaces.base import BaseProvider

class ProviderManager:
    SUPPORTED_PROVIDERS = [
        "gemini",
        "openai",
        "claude",
        "azure_openai",
        "openrouter",
        "ollama",
        "vllm",
        "lm_studio"
    ]

    def __init__(self):
        self._providers: Dict[str, Dict[str, Any]] = {}
        # Pre-register built-in provider descriptors
        for name in self.SUPPORTED_PROVIDERS:
            self._providers[name] = {
                "name": name,
                "status": "registered",
                "registered_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "instance": None
            }

    def register_provider(self, name: str, provider_instance: Optional[BaseProvider] = None, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        key = name.lower()
        entry = {
            "name": key,
            "status": "active" if provider_instance else "registered",
            "registered_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "instance": provider_instance,
            "metadata": metadata or {}
        }
        self._providers[key] = entry
        return entry

    def is_provider_registered(self, name: str) -> bool:
        return name.lower() in self._providers

    def get_provider_info(self, name: str) -> Optional[Dict[str, Any]]:
        return self._providers.get(name.lower())

    def list_registered_providers(self) -> List[str]:
        return sorted(list(self._providers.keys()))

    def get_active_provider(self, name: str) -> Optional[BaseProvider]:
        info = self._providers.get(name.lower())
        if info:
            return info.get("instance")
        return None
