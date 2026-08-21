from typing import Dict, Any, Optional

class FeatureFlagManager:
    """
    Manages dynamic feature flags and capability toggles across runtime engines.
    """
    def __init__(self):
        self._flags: Dict[str, bool] = {
            "enable_evolution_autofix": True,
            "enable_strict_security_scan": True,
            "enable_vector_memory": True,
            "enable_collaboration_voting": True,
            "enable_ab_testing": True
        }

    def is_enabled(self, flag_name: str, default: bool = False) -> bool:
        return self._flags.get(flag_name, default)

    def set_flag(self, flag_name: str, enabled: bool):
        self._flags[flag_name] = enabled

    def list_flags(self) -> Dict[str, bool]:
        return dict(self._flags)
