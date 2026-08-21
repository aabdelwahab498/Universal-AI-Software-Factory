"""
Layout Manager (v0.14.0)
Manages dockable panel layout presets (Default, Debugging, Analytics, Focus Mode)
and custom grid/flex window configurations.
"""

from typing import Dict, Any, List, Optional


class LayoutManager:
    """
    Manages IDE layout presets and resizable panel split configurations.
    """

    PRESETS: Dict[str, Dict[str, Any]] = {
        "Default": {
            "left_sidebar": {"visible": True, "width_px": 280, "active_tab": "explorer"},
            "main_editor": {"visible": True, "split": "single"},
            "right_sidebar": {"visible": True, "width_px": 320, "active_tab": "ai_console"},
            "bottom_panel": {"visible": True, "height_px": 240, "active_tab": "output"}
        },
        "Debugging": {
            "left_sidebar": {"visible": True, "width_px": 300, "active_tab": "explorer"},
            "main_editor": {"visible": True, "split": "vertical"},
            "right_sidebar": {"visible": True, "width_px": 350, "active_tab": "runtime_dashboard"},
            "bottom_panel": {"visible": True, "height_px": 300, "active_tab": "terminal"}
        },
        "Analytics": {
            "left_sidebar": {"visible": False, "width_px": 0, "active_tab": ""},
            "main_editor": {"visible": True, "split": "grid"},
            "right_sidebar": {"visible": True, "width_px": 400, "active_tab": "metrics_dashboard"},
            "bottom_panel": {"visible": True, "height_px": 200, "active_tab": "logs"}
        },
        "Focus Mode": {
            "left_sidebar": {"visible": False, "width_px": 0, "active_tab": ""},
            "main_editor": {"visible": True, "split": "single"},
            "right_sidebar": {"visible": False, "width_px": 0, "active_tab": ""},
            "bottom_panel": {"visible": False, "height_px": 0, "active_tab": ""}
        }
    }

    def __init__(self, current_preset: str = "Default"):
        self.active_preset_name: str = current_preset if current_preset in self.PRESETS else "Default"
        self.custom_presets: Dict[str, Dict[str, Any]] = {}

    def get_current_layout(self) -> Dict[str, Any]:
        """Returns active layout configuration."""
        if self.active_preset_name in self.custom_presets:
            return self.custom_presets[self.active_preset_name]
        return self.PRESETS.get(self.active_preset_name, self.PRESETS["Default"])

    def apply_preset(self, preset_name: str) -> Dict[str, Any]:
        """Applies a layout preset by name."""
        if preset_name in self.PRESETS or preset_name in self.custom_presets:
            self.active_preset_name = preset_name
            return self.get_current_layout()
        raise ValueError(f"Layout preset '{preset_name}' does not exist.")

    def list_presets(self) -> List[str]:
        """Lists all available preset names."""
        return list(self.PRESETS.keys()) + list(self.custom_presets.keys())

    def save_custom_preset(self, name: str, config: Dict[str, Any]) -> bool:
        """Saves a custom user layout preset."""
        self.custom_presets[name] = config
        self.active_preset_name = name
        return True
