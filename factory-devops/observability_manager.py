"""
Observability Manager (v0.16.0)
OpenTelemetry distributed tracing spans, log correlation, and APM performance monitoring.
"""

import time
import uuid
from typing import Dict, Any, List, Optional


class ObservabilityManager:
    """
    Manages distributed tracing spans and APM telemetry correlation.
    """

    def __init__(self):
        self.traces: Dict[str, List[Dict[str, Any]]] = {}

    def start_trace(self, operation_name: str) -> str:
        """Starts a new distributed trace."""
        trace_id = f"TRACE-{uuid.uuid4().hex[:8].upper()}"
        span = {
            "span_id": f"SPAN-{uuid.uuid4().hex[:4]}",
            "operation": operation_name,
            "start_time": time.time(),
            "status": "RUNNING"
        }
        self.traces[trace_id] = [span]
        return trace_id

    def finish_trace(self, trace_id: str) -> Dict[str, Any]:
        """Completes an active trace."""
        if trace_id in self.traces:
            spans = self.traces[trace_id]
            for s in spans:
                s["status"] = "COMPLETED"
                s["duration_ms"] = (time.time() - s["start_time"]) * 1000.0
            return {"trace_id": trace_id, "spans": spans}
        raise KeyError(f"Trace '{trace_id}' not found.")
