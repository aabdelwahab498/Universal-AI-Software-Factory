"""
Notification Center (v0.14.0)
Collects notifications across all factory subsystems via ControlEngine events.
Filters notifications by severity: Info, Warning, Error, Critical.
"""

import time
import uuid
from typing import Dict, Any, List, Optional

try:
    from .workspace_api import WorkspaceAPI
except ImportError:
    from workspace_api import WorkspaceAPI


class NotificationCenter:
    """
    Central Notification Hub collecting and categorizing engine events and system alerts.
    """

    LEVELS = ["Info", "Warning", "Error", "Critical"]

    def __init__(self, api: Optional[WorkspaceAPI] = None):
        self.api: WorkspaceAPI = api or WorkspaceAPI()
        self.notifications: List[Dict[str, Any]] = []

        # Automatically register listener on ControlEngine event coordinator
        try:
            self.api.subscribe_event("*", self._handle_event)
        except Exception:
            pass

    def notify(
        self,
        title: str,
        message: str,
        level: str = "Info",
        source: str = "System",
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Creates a new notification entry."""
        if level not in self.LEVELS:
            level = "Info"

        notification = {
            "id": str(uuid.uuid4()),
            "title": title,
            "message": message,
            "level": level,
            "source": source,
            "metadata": metadata or {},
            "read": False,
            "timestamp": time.time()
        }
        self.notifications.append(notification)
        return notification

    def get_notifications(
        self,
        level: Optional[str] = None,
        unread_only: bool = False
    ) -> List[Dict[str, Any]]:
        """Returns filtered notifications list."""
        filtered = self.notifications
        if level:
            filtered = [n for n in filtered if n["level"].lower() == level.lower()]
        if unread_only:
            filtered = [n for n in filtered if not n["read"]]
        return filtered

    def mark_as_read(self, notification_id: str) -> bool:
        """Marks a notification as read."""
        for n in self.notifications:
            if n["id"] == notification_id:
                n["read"] = True
                return True
        return False

    def mark_all_read(self):
        """Marks all notifications as read."""
        for n in self.notifications:
            n["read"] = True

    def clear_all(self):
        """Clears all notifications."""
        self.notifications.clear()

    def get_unread_count(self) -> int:
        """Returns total unread notifications count."""
        return sum(1 for n in self.notifications if not n["read"])

    def _handle_event(self, event_type: str, payload: Dict[str, Any]):
        """Event subscriber callback handling ControlEngine events."""
        level = "Info"
        if "error" in event_type.lower() or "fail" in event_type.lower():
            level = "Error"
        elif "warn" in event_type.lower() or "degraded" in event_type.lower():
            level = "Warning"
        elif "critical" in event_type.lower() or "fatal" in event_type.lower():
            level = "Critical"

        self.notify(
            title=f"System Event: {event_type}",
            message=str(payload),
            level=level,
            source="ControlEngine",
            metadata={"event_type": event_type}
        )
