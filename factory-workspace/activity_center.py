"""
Activity Center (v0.14.0)
Monitors active background operations, user activity stream, and execution events timeline.
"""

import time
import uuid
from typing import Dict, Any, List, Optional


class ActivityCenter:
    """
    Activity monitor tracking active background tasks and historical events timeline.
    """

    def __init__(self):
        self.activities: List[Dict[str, Any]] = []

    def record_activity(
        self,
        activity_type: str,
        description: str,
        metadata: Optional[Dict[str, Any]] = None,
        status: str = "COMPLETED"
    ) -> Dict[str, Any]:
        """Records a new activity event."""
        activity = {
            "activity_id": str(uuid.uuid4()),
            "type": activity_type,
            "description": description,
            "metadata": metadata or {},
            "status": status,
            "timestamp": time.time()
        }
        self.activities.append(activity)
        return activity

    def get_active_activities(self) -> List[Dict[str, Any]]:
        """Returns list of currently running/pending activities."""
        return [act for act in self.activities if act["status"] in ["RUNNING", "PENDING"]]

    def get_activity_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Returns historical activity log entries."""
        return self.activities[-limit:]

    def clear_history(self):
        """Clears completed activity history."""
        self.activities = [act for act in self.activities if act["status"] in ["RUNNING", "PENDING"]]
