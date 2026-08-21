"""
Mobile Factory Benchmarking & Hardening Package (v1.0.0)
Exposes FlutterProjectProfiler, ArchitectureFingerprintEngine, ProjectQualityAnalyzer,
TechnicalDebtScanner, MobileBenchmarkEngine, ProjectHardeningGate, BenchmarkingAdapter,
and benchmarking domain models.
"""

from __future__ import annotations

from mobile_factory.benchmarking.project_profiler import FlutterProjectProfiler, FlutterProjectProfile
from mobile_factory.benchmarking.architecture_fingerprint import (
    ArchitectureFingerprintEngine, ArchitectureFingerprint
)
from mobile_factory.benchmarking.quality_metrics import ProjectQualityAnalyzer, QualityMetricsReport
from mobile_factory.benchmarking.debt_scanner import (
    TechnicalDebtScanner, TechnicalDebtItem, TechnicalDebtReport
)
from mobile_factory.benchmarking.benchmark_engine import MobileBenchmarkEngine, BenchmarkReport
from mobile_factory.benchmarking.hardening_gate import ProjectHardeningGate, HardeningResult
from mobile_factory.benchmarking.pipeline_adapter import BenchmarkingAdapter

__all__ = [
    "FlutterProjectProfiler",
    "FlutterProjectProfile",
    "ArchitectureFingerprintEngine",
    "ArchitectureFingerprint",
    "ProjectQualityAnalyzer",
    "QualityMetricsReport",
    "TechnicalDebtScanner",
    "TechnicalDebtItem",
    "TechnicalDebtReport",
    "MobileBenchmarkEngine",
    "BenchmarkReport",
    "ProjectHardeningGate",
    "HardeningResult",
    "BenchmarkingAdapter",
]
