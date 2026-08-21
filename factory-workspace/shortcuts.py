"""
Shortcuts (v0.14.0)
Keyboard shortcuts manager mapping keybindings to IDE actions with custom rebinding support.
"""

from typing import Dict, Any, Optional


class KeyboardShortcutsManager:
    """
    Manages keyboard shortcuts and action keybindings.
    """

    DEFAULT_SHORTCUTS: Dict[str, str] = {
        "command_palette.toggle": "Ctrl+Shift+P",
        "project_explorer.toggle": "Ctrl+B",
        "terminal.toggle": "Ctrl+`",
        "ai_console.focus": "Ctrl+Shift+A",
        "workspace.save": "Ctrl+S",
        "workspace.close_tab": "Ctrl+W",
        "quick_search.focus": "Ctrl+F",
        "theme.toggle": "Ctrl+K Ctrl+T"
    }

    def __init__(self, custom_shortcuts: Optional[Dict[str, str]] = None):
        self.shortcuts: Dict[str, str] = dict(self.DEFAULT_SHORTCUTS)
        if custom_shortcuts:
            self.shortcuts.update(custom_shortcuts)

    def get_all_shortcuts(self) -> Dict[str, str]:
        """Returns map of all action IDs to keybindings."""
        return dict(self.shortcuts)

    def get_shortcut_for_action(self, action_id: str) -> Optional[str]:
        """Gets keybinding string for action ID."""
        return self.shortcuts.get(action_id)

    def bind_shortcut(self, action_id: str, keybinding: str) -> bool:
        """Binds an action ID to a keybinding."""
        self.shortcuts[action_id] = keybinding
        return True

    def reset_to_defaults(self) -> Dict[str, str]:
        """Resets keybindings to factory defaults."""
        self.shortcuts = dict(self.DEFAULT_SHORTCUTS)
        return dict(self.shortcuts)
