"""
Log Aggregation (v0.18.0)
Structured JSON log collector and ElasticSearch / OpenSearch log pipeline aggregator.
"""

import time
from typing import Dict, Any, List, Optional


class LogAggregation:
    """
    Collects and indexes structured application logs.
    """

    def __init__(self):
        self.log_entries: List[Dict[str, Any]] = []

    def ingest_log(self, level: str, message: str, service: str = "production_core") -> Dict[str, Any]:
        """Ingests a log entry."""
        entry = {
            "timestamp": time.time(),
            "level": level.upper(),
            "message": message,
            "service": service
        }
        self.log_entries.append(entry)
        return entry

    def query_logs(self, level: Optional[str] = None) -> List[Dict[str, Any]]:
        """Queries aggregated logs."""
        if level:
            return [l for l in self.log_entries if l["level"] == level.upper()]
        return self.log_entries
