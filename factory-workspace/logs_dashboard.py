"""
Logs Dashboard (v0.14.0)
Aggregated log exploration dashboard supporting log query filtering across subsystems,
levels, and sources.
"""

from typing import Dict, Any, List, Optional
try:
    from .output_console import OutputConsole
except ImportError:
    from output_console import OutputConsole


class LogsDashboard:
    """
    Log Exploration Dashboard providing system-wide log analytics.
    """

    def __init__(self, console: Optional[OutputConsole] = None):
        self.console: OutputConsole = console or OutputConsole()

    def query_logs(
        self,
        source: Optional[str] = None,
        level: Optional[str] = None,
        search: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Queries console logs with source, level, and text search parameters."""
        logs = self.console.get_logs(channel=source, level=level, limit=500)
        if search:
            search_lower = search.lower()
            logs = [log for log in logs if search_lower in log["message"].lower()]
        return logs

    def get_log_counts_by_level(self) -> Dict[str, int]:
        """Calculates log entry counts grouped by severity level."""
        counts = {"INFO": 0, "WARNING": 0, "ERROR": 0, "CRITICAL": 0}
        for log in self.console.get_logs(limit=1000):
            lvl = log.get("level", "INFO").upper()
            counts[lvl] = counts.get(lvl, 0) + 1
        return counts

    def get_log_distribution(self) -> Dict[str, int]:
        """Calculates log distribution by channel source."""
        dist: Dict[str, int] = {}
        for log in self.console.get_logs(limit=1000):
            ch = log.get("channel", "System")
            dist[ch] = dist.get(ch, 0) + 1
        return dist
