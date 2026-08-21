"""
Panel Manager (v0.14.0)
Dockable panel state manager for controlling visibility, active tabs, and docking positions
of Left Sidebar, Right Sidebar, Bottom Panel, and Main Editor split panes.
"""

from typing import Dict, Any, List, Optional


class PanelManager:
    """
    Manages registration, docking states, and visibility toggles of IDE UI panels.
    """

    def __init__(self):
        self.panels: Dict[str, Dict[str, Any]] = {
            "left_sidebar": {
                "title": "Project Explorer",
                "position": "left",
                "visible": True,
                "docked": True,
                "active_tab": "explorer"
            },
            "right_sidebar": {
                "title": "AI & System Assist",
                "position": "right",
                "visible": True,
                "docked": True,
                "active_tab": "ai_console"
            },
            "bottom_panel": {
                "title": "Terminal & Output Logs",
                "position": "bottom",
                "visible": True,
                "docked": True,
                "active_tab": "output"
            },
            "main_editor": {
                "title": "Main Editor Viewport",
                "position": "center",
                "visible": True,
                "docked": True,
                "active_tab": "welcome"
            }
        }

    def register_panel(
        self,
        panel_id: str,
        title: str,
        position: str,
        visible: bool = True,
        active_tab: Optional[str] = None
    ):
        """Registers or updates a panel configuration."""
        self.panels[panel_id] = {
            "title": title,
            "position": position,
            "visible": visible,
            "docked": True,
            "active_tab": active_tab or panel_id
        }

    def toggle_panel(self, panel_id: str) -> bool:
        """Toggles visibility of a panel."""
        if panel_id in self.panels:
            self.panels[panel_id]["visible"] = not self.panels[panel_id]["visible"]
            return self.panels[panel_id]["visible"]
        raise KeyError(f"Panel '{panel_id}' not found.")

    def set_panel_visibility(self, panel_id: str, visible: bool):
        """Sets panel visibility explicitly."""
        if panel_id in self.panels:
            self.panels[panel_id]["visible"] = visible

    def get_panel_state(self, panel_id: str) -> Dict[str, Any]:
        """Gets state configuration for a panel."""
        if panel_id in self.panels:
            return dict(self.panels[panel_id])
        raise KeyError(f"Panel '{panel_id}' not found.")

    def list_panels(self) -> Dict[str, Dict[str, Any]]:
        """Lists all registered panel configurations."""
        return dict(self.panels)
