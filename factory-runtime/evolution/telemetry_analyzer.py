from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

@dataclass
class TelemetrySummary:
    total_events: int
    error_count: int
    avg_latency_ms: float
    bottlenecks: List[str] = field(default_factory=list)

class TelemetryAnalyzer:
    """
    Aggregates runtime execution metrics and identifies pipeline latency bottlenecks.
    """
    def summarize_telemetry(self, event_logs: List[Dict[str, Any]]) -> TelemetrySummary:
        total = len(event_logs)
        errors = sum(1 for e in event_logs if e.get("result") in ["FAILED", "DENIED", "ERROR"])
        latencies = [e.get("latency_ms", 100.0) for e in event_logs]
        avg_lat = sum(latencies) / len(latencies) if latencies else 0.0

        bottlenecks = []
        if avg_lat > 3000.0:
            bottlenecks.append("High latency in provider API response times (>3s).")

        return TelemetrySummary(
            total_events=total,
            error_count=errors,
            avg_latency_ms=round(avg_lat, 2),
            bottlenecks=bottlenecks
        )
