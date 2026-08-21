"""
Workspace Router (v0.14.0)
Message and command router connecting workspace UI panels, AI Console, Command Palette,
and the WorkspaceAPI boundary.
"""

from typing import Dict, Any, List, Optional, Callable
import time

try:
    from .workspace_api import WorkspaceAPI
except ImportError:
    from workspace_api import WorkspaceAPI


class WorkspaceRouter:
    """
    Central workspace event and command dispatching router.
    """

    def __init__(self, api: Optional[WorkspaceAPI] = None):
        self.api: WorkspaceAPI = api or WorkspaceAPI()
        self.handlers: Dict[str, List[Callable[[Dict[str, Any]], Dict[str, Any]]]] = {}
        self.routing_log: List[Dict[str, Any]] = []

    def register_handler(self, channel: str, handler: Callable[[Dict[str, Any]], Dict[str, Any]]):
        """Registers a message/event handler for a specific channel."""
        if channel not in self.handlers:
            self.handlers[channel] = []
        self.handlers[channel].append(handler)

    def route_command(self, channel: str, payload: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Routes a command or message through registered channel handlers.
        """
        results = []
        log_entry = {
            "channel": channel,
            "payload": payload,
            "timestamp": time.time(),
            "status": "routed"
        }

        if channel in self.handlers:
            for handler in self.handlers[channel]:
                try:
                    res = handler(payload)
                    results.append(res)
                except Exception as e:
                    results.append({"error": str(e), "status": "FAILED"})

        self.routing_log.append(log_entry)
        
        # Publish event via WorkspaceAPI for system-wide visibility
        self.api.publish_event(
            event_type="WorkspaceRouteDispatched",
            payload={"channel": channel, "handlers_count": len(self.handlers.get(channel, []))}
        )

        return results

    def route_event(self, event_type: str, data: Dict[str, Any]):
        """Publishes a workspace event to the ControlEngine event coordinator."""
        self.api.publish_event(event_type=event_type, payload=data)

    def get_routing_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Returns recent routing log history."""
        return self.routing_log[-limit:]
