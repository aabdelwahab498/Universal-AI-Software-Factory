"""
Window Manager (v0.14.0)
Window states, multi-window instances, and split pane viewport manager.
"""

import uuid
from typing import Dict, Any, List, Optional


class WindowManager:
    """
    Manages top-level IDE windows, viewports, and editor split pane states.
    """

    def __init__(self):
        self.windows: Dict[str, Dict[str, Any]] = {}
        # Create primary main window
        self.create_window(title="Universal AI Software Factory IDE", bounds={"width": 1920, "height": 1080})

    def create_window(self, title: str, bounds: Optional[Dict[str, int]] = None) -> str:
        """Creates a new window instance."""
        window_id = str(uuid.uuid4())
        self.windows[window_id] = {
            "window_id": window_id,
            "title": title,
            "bounds": bounds or {"width": 1280, "height": 800},
            "focused": len(self.windows) == 0,
            "panes": ["pane_main"],
            "active_pane": "pane_main"
        }
        return window_id

    def close_window(self, window_id: str) -> bool:
        """Closes a window instance."""
        if window_id in self.windows:
            del self.windows[window_id]
            return True
        return False

    def split_pane(self, window_id: str, direction: str = "vertical") -> str:
        """Splits an active editor pane vertically or horizontally."""
        if window_id not in self.windows:
            raise KeyError(f"Window '{window_id}' not found.")

        new_pane_id = f"pane_{uuid.uuid4().hex[:6]}"
        self.windows[window_id]["panes"].append(new_pane_id)
        self.windows[window_id]["active_pane"] = new_pane_id
        return new_pane_id

    def get_window_states(self) -> List[Dict[str, Any]]:
        """Returns list of active window states."""
        return list(self.windows.values())
