"""
Benchmark Engine (v1.0.0)
Benchmarks every factory engine over time, tracking historical trends and performance regression.
"""

from __future__ import annotations
import time
from typing import Dict, Any, List
from mobile_factory.evolution_engine.models import PerformanceSnapshot


class BenchmarkEngine:
    """
    Tracks long-term historical performance benchmarks across factory evolution iterations.
    """

    def __init__(self) -> None:
        self.snapshots: List[PerformanceSnapshot] = []

    def record_snapshot(self, snapshot: PerformanceSnapshot) -> None:
        self.snapshots.append(snapshot)

    def analyze_trends(self) -> Dict[str, Any]:
        """
        Computes trend analysis across recorded benchmarks.
        """
        if not self.snapshots:
            return {"status": "NO_DATA", "trend": "STABLE"}

        first = self.snapshots[0]
        latest = self.snapshots[-1]

        success_delta = latest.overall_success_rate - first.overall_success_rate
        cost_delta = latest.total_ai_cost_usd - first.total_ai_cost_usd

        return {
            "total_benchmarks": len(self.snapshots),
            "initial_success_rate": first.overall_success_rate,
            "latest_success_rate": latest.overall_success_rate,
            "success_rate_delta_pct": round(success_delta * 100.0, 2),
            "cost_delta_usd": round(cost_delta, 2),
            "trend": "IMPROVING" if success_delta >= 0 else "REGRESSING"
        }
