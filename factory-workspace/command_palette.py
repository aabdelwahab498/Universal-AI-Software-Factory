"""
Command Palette (v0.14.0)
Quick search command palette supporting fuzzy matching across registered workspace actions,
dashboard navigation, and CommandCenter dispatches.
"""

from typing import Dict, Any, List, Optional, Callable


class CommandPalette:
    """
    Command Palette indexing and fuzzy search execution interface.
    """

    def __init__(self):
        self.commands: Dict[str, Dict[str, Any]] = {}
        self._register_default_commands()

    def register_command(
        self,
        command_id: str,
        title: str,
        category: str,
        handler: Callable,
        shortcut: Optional[str] = None
    ):
        """Registers a command into the palette registry."""
        self.commands[command_id] = {
            "command_id": command_id,
            "title": title,
            "category": category,
            "handler": handler,
            "shortcut": shortcut
        }

    def search_commands(self, query: str) -> List[Dict[str, Any]]:
        """Fuzzy searches commands by title, category, or ID."""
        if not query:
            return self.list_all_commands()

        query_lower = query.lower()
        results = []
        for cmd in self.commands.values():
            if (
                query_lower in cmd["title"].lower() or
                query_lower in cmd["category"].lower() or
                query_lower in cmd["command_id"].lower()
            ):
                results.append({
                    "command_id": cmd["command_id"],
                    "title": cmd["title"],
                    "category": cmd["category"],
                    "shortcut": cmd["shortcut"]
                })
        return results

    def execute_command(self, command_id: str, *args, **kwargs) -> Any:
        """Executes a registered command by command_id."""
        if command_id not in self.commands:
            raise KeyError(f"Command '{command_id}' not found in CommandPalette.")
        handler = self.commands[command_id]["handler"]
        return handler(*args, **kwargs)

    def list_all_commands(self) -> List[Dict[str, Any]]:
        """Lists all registered palette commands."""
        return [
            {
                "command_id": cmd["command_id"],
                "title": cmd["title"],
                "category": cmd["category"],
                "shortcut": cmd["shortcut"]
            }
            for cmd in self.commands.values()
        ]

    def _register_default_commands(self):
        """Registers built-in workspace commands."""
        def dummy_action(name: str):
            return lambda: f"Executed {name}"

        self.register_command("workspace.open", "Open Workspace", "Workspace", dummy_action("Open Workspace"), "Ctrl+O")
        self.register_command("workspace.close", "Close Workspace", "Workspace", dummy_action("Close Workspace"), "Ctrl+W")
        self.register_command("project.create", "Create New Project", "Project", dummy_action("Create Project"))
        self.register_command("tests.run", "Run All Tests", "Testing", dummy_action("Run Tests"), "Ctrl+Shift+T")
        self.register_command("security.scan", "Run Security Scan", "Security", dummy_action("Run Security Scan"))
        self.register_command("evolution.run", "Run Evolution Cycle", "Evolution", dummy_action("Run Evolution Cycle"))
        self.register_command("layout.focus", "Toggle Focus Mode", "Layout", dummy_action("Toggle Focus Mode"))
