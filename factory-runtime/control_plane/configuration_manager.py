from typing import Dict, Any, Optional

class ConfigurationManager:
    """
    Centralized configuration management supporting default settings, environment variables, and runtime overrides.
    """
    def __init__(self, defaults: Optional[Dict[str, Any]] = None):
        self._config: Dict[str, Any] = defaults or {
            "runtime": {"workers": 8, "timeout_seconds": 300},
            "security": {"strict_mode": True, "sandbox_enabled": True},
            "providers": {"default_provider": "gemini", "retry_limit": 3},
            "evolution": {"auto_experiment": True}
        }
        self._overrides: Dict[str, Any] = {}

    def get(self, key_path: str, default: Any = None) -> Any:
        # Check runtime overrides first
        if key_path in self._overrides:
            return self._overrides[key_path]

        keys = key_path.split(".")
        val = self._config
        for k in keys:
            if isinstance(val, dict) and k in val:
                val = val[k]
            else:
                return default
        return val

    def set_override(self, key_path: str, value: Any):
        self._overrides[key_path] = value

    def clear_overrides(self):
        self._overrides.clear()
