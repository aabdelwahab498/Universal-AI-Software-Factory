"""
Config Registry (v0.18.0)
Centralized configuration registry managing versioned environment parameters.
"""

from typing import Dict, Any, List, Optional


class ConfigRegistry:
    """
    Centralized store for global platform and service configurations.
    """

    def __init__(self):
        self.configs: Dict[str, Any] = {
            "GLOBAL_MAX_WORKERS": 256,
            "DEFAULT_LOG_LEVEL": "INFO"
        }

    def set_config(self, key: str, value: Any):
        """Sets a configuration parameter."""
        self.configs[key] = value

    def get_config(self, key: str, default_val: Any = None) -> Any:
        """Retrieves a configuration parameter."""
        return self.configs.get(key, default_val)
