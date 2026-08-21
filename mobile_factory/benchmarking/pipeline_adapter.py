"""
Benchmarking Pipeline Adapter (v1.0.0)
Integrates Sprint 5.2 MobileBenchmarkEngine and ProjectHardeningGate into the Mobile Factory Pipeline via adapter interface.
"""

from __future__ import annotations
from pathlib import Path
from typing import Dict, Any, Optional
from mobile_factory.benchmarking.benchmark_engine import MobileBenchmarkEngine, BenchmarkReport
from mobile_factory.benchmarking.hardening_gate import ProjectHardeningGate, HardeningResult


class BenchmarkingAdapter:
    """Adapter component wrapping MobileBenchmarkEngine and ProjectHardeningGate."""

    def __init__(
        self,
        engine: Optional[MobileBenchmarkEngine] = None,
        hardening_gate: Optional[ProjectHardeningGate] = None
    ) -> None:
        self.engine = engine or MobileBenchmarkEngine()
        self.hardening_gate = hardening_gate or ProjectHardeningGate()

    def run_benchmark(self, workspace_root: Path) -> Dict[str, Any]:
        """Runs benchmark engine and returns report dictionary."""
        report = self.engine.benchmark_project(workspace_root)
        hardening = self.hardening_gate.evaluate_hardening(report)
        return {
            "benchmark": report.to_dict(),
            "hardening": hardening.to_dict()
        }
