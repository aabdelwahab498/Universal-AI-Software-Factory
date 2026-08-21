from typing import Dict, Any, Type, Optional, List
from .base_provider import BaseProvider
from .provider_config import ProviderConfig

class ProviderFactory:
    def __init__(self):
        self._driver_classes: Dict[str, Type[BaseProvider]] = {}

    def register_driver_class(self, driver_type: str, driver_cls: Type[BaseProvider]) -> None:
        self._driver_classes[driver_type.lower()] = driver_cls

    def create_provider(self, config: ProviderConfig) -> BaseProvider:
        driver_type = config.driver_type.lower()
        driver_cls = self._driver_classes.get(driver_type)

        if not driver_cls:
            # Fallback to MockDriver if driver type is unregistered
            from .drivers.mock_driver import MockDriver
            driver_cls = MockDriver

        provider_inst = driver_cls(provider_id=config.provider_id, config=config.to_dict())
        return provider_inst

    def get_registered_drivers(self) -> List[str]:
        return list(self._driver_classes.keys())
