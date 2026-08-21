"""
Settings Manager (v0.14.0)
Workspace settings read/write, schema validation, and import/export manager.
"""

import json
from typing import Dict, Any, List, Optional


class SettingsManager:
    """
    Manages workspace settings persistence, validation, and JSON import/export.
    """

    DEFAULT_SETTINGS: Dict[str, Any] = {
        "workspace.auto_save": True,
        "workspace.auto_save_interval_sec": 30,
        "workspace.telemetry_enabled": True,
        "workspace.max_terminal_history": 1000,
        "workspace.default_project_type": "python",
        "workspace.log_level": "INFO"
    }

    def __init__(self, initial_settings: Optional[Dict[str, Any]] = None):
        self.settings: Dict[str, Any] = dict(self.DEFAULT_SETTINGS)
        if initial_settings:
            self.settings.update(initial_settings)

    def get_setting(self, key: str, default: Any = None) -> Any:
        """Retrieves setting value by key."""
        return self.settings.get(key, default if default is not None else self.DEFAULT_SETTINGS.get(key))

    def set_setting(self, key: str, value: Any) -> bool:
        """Sets a setting key value."""
        self.settings[key] = value
        return True

    def get_all_settings(self) -> Dict[str, Any]:
        """Returns dictionary of all settings."""
        return dict(self.settings)

    def validate_settings(self) -> bool:
        """Validates settings types against default schema."""
        for key, val in self.settings.items():
            if key in self.DEFAULT_SETTINGS:
                expected_type = type(self.DEFAULT_SETTINGS[key])
                if not isinstance(val, expected_type):
                    return False
        return True

    def export_settings(self) -> str:
        """Exports settings to JSON string."""
        return json.dumps(self.settings, indent=2)

    def import_settings(self, json_str: str) -> bool:
        """Imports settings from JSON string."""
        try:
            data = json.loads(json_str)
            if isinstance(data, dict):
                self.settings.update(data)
                return self.validate_settings()
            return False
        except Exception:
            return False
