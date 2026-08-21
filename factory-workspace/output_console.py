"""
Output Console (v0.14.0)
Unified runtime logs viewer displaying Agent logs, Execution logs, Provider logs, Security logs,
and System logs.
"""

import time
from typing import Dict, Any, List, Optional


class OutputConsole:
    """
    Unified Runtime Logs Console for displaying live output streams from all factory channels.
    """

    CHANNELS = ["Agent", "Execution", "Provider", "Security", "System"]

    def __init__(self):
        self.logs: List[Dict[str, Any]] = []

    def append_log(
        self,
        channel: str,
        level: str,
        message: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Appends a new log line entry."""
        if channel not in self.CHANNELS:
            channel = "System"

        entry = {
            "channel": channel,
            "level": level.upper(),
            "message": message,
            "metadata": metadata or {},
            "timestamp": time.time()
        }
        self.logs.append(entry)
        return entry

    def get_logs(
        self,
        channel: Optional[str] = None,
        level: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Filters log entries by channel and severity level."""
        filtered = self.logs
        if channel:
            filtered = [log for log in filtered if log["channel"].lower() == channel.lower()]
        if level:
            filtered = [log for log in filtered if log["level"] == level.upper()]
        return filtered[-limit:]

    def search_logs(self, query: str, channel: Optional[str] = None) -> List[Dict[str, Any]]:
        """Searches log messages matching query string."""
        query_lower = query.lower()
        logs_to_search = self.get_logs(channel=channel, limit=1000)
        return [log for log in logs_to_search if query_lower in log["message"].lower()]

    def clear_channel(self, channel: str):
        """Clears logs for a specified channel."""
        self.logs = [log for log in self.logs if log["channel"].lower() != channel.lower()]

    def clear_all(self):
        """Clears all console output logs."""
        self.logs.clear()
