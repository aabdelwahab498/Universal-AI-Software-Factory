"""
Navigation History (v0.14.0)
Navigation history stack supporting forward/backward view history tracking across
workspace panels, active documents, and dashboards.
"""

from typing import Dict, Any, List, Optional


class NavigationHistory:
    """
    Back/Forward navigation stack for IDE viewports and panel states.
    """

    def __init__(self, max_history: int = 100):
        self.max_history: int = max_history
        self.back_stack: List[Dict[str, Any]] = []
        self.forward_stack: List[Dict[str, Any]] = []
        self.current_entry: Optional[Dict[str, Any]] = None

    def navigate_to(self, view_id: str, params: Optional[Dict[str, Any]] = None):
        """Pushes a new view state to the navigation history."""
        if self.current_entry:
            self.back_stack.append(self.current_entry)
            if len(self.back_stack) > self.max_history:
                self.back_stack.pop(0)

        self.current_entry = {
            "view_id": view_id,
            "params": params or {}
        }
        self.forward_stack.clear()

    def back(self) -> Optional[Dict[str, Any]]:
        """Navigates back to the previous view state."""
        if not self.can_go_back():
            return None

        if self.current_entry:
            self.forward_stack.append(self.current_entry)

        self.current_entry = self.back_stack.pop()
        return self.current_entry

    def forward(self) -> Optional[Dict[str, Any]]:
        """Navigates forward to the next view state."""
        if not self.can_go_forward():
            return None

        if self.current_entry:
            self.back_stack.append(self.current_entry)

        self.current_entry = self.forward_stack.pop()
        return self.current_entry

    def can_go_back(self) -> bool:
        """Returns True if backward navigation is available."""
        return len(self.back_stack) > 0

    def can_go_forward(self) -> bool:
        """Returns True if forward navigation is available."""
        return len(self.forward_stack) > 0

    def get_current_view(self) -> Optional[Dict[str, Any]]:
        """Returns active view state dict."""
        return self.current_entry
