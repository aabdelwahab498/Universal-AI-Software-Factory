"""
Monitoring Manager (v0.16.0)
OpenTelemetry metrics collector, Prometheus metrics exporter, Grafana dashboard builder,
and AlertManager rules exporter.
"""

from typing import Dict, Any, List, Optional


class MonitoringManager:
    """
    Manages operational telemetry metrics, Prometheus exporters, and Grafana dashboards.
    """

    def __init__(self):
        self.metrics: Dict[str, float] = {
            "http_requests_total": 14250.0,
            "http_request_duration_seconds_avg": 0.045,
            "cpu_utilization_ratio": 0.28,
            "memory_usage_bytes": 536870912.0
        }

    def export_prometheus_metrics(self) -> str:
        """Exports metrics formatted for Prometheus scraping."""
        lines = []
        for k, v in self.metrics.items():
            lines.append(f"# TYPE {k} gauge\n{k} {v}")
        return "\n".join(lines)

    def export_grafana_dashboard_json(self) -> Dict[str, Any]:
        """Generates Grafana dashboard JSON specification."""
        return {
            "title": "Universal AI Software Factory SDLC Dashboard",
            "panels": [
                {"title": "HTTP Requests Rate", "type": "graph", "targets": [{"expr": "rate(http_requests_total[5m])"}]},
                {"title": "CPU Utilization", "type": "gauge", "targets": [{"expr": "cpu_utilization_ratio"}]}
            ]
        }

    def get_alert_rules(self) -> List[Dict[str, Any]]:
        """Returns AlertManager alert rules."""
        return [
            {
                "alert": "HighCpuUsage",
                "expr": "cpu_utilization_ratio > 0.85",
                "for": "5m",
                "severity": "critical"
            }
        ]
