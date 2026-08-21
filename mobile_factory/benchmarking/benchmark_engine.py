"""
Mobile Benchmark Engine Facade (v1.0.0)
Consolidates Project Profiler, Architecture Fingerprint Engine, Quality Metrics, and Technical Debt Scanner into master BenchmarkReports.
"""

from __future__ import annotations
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any, Optional
from mobile_factory.benchmarking.project_profiler import FlutterProjectProfiler, FlutterProjectProfile
from mobile_factory.benchmarking.architecture_fingerprint import ArchitectureFingerprintEngine, ArchitectureFingerprint
from mobile_factory.benchmarking.quality_metrics import ProjectQualityAnalyzer, QualityMetricsReport
from mobile_factory.benchmarking.debt_scanner import TechnicalDebtScanner, TechnicalDebtReport


@dataclass
class BenchmarkReport:
    """Master benchmark report output combining profiling, fingerprinting, quality scores, and debt items."""
    project_name: str
    architecture_type: str
    architecture_confidence: float
    quality_score: float
    technical_debt_level: str  # CRITICAL, HIGH, MEDIUM, LOW
    transformation_readiness: str  # HIGH, MEDIUM, LOW
    project_profile: FlutterProjectProfile
    fingerprint: ArchitectureFingerprint
    quality_metrics: QualityMetricsReport
    debt_report: TechnicalDebtReport
    report_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Serializes benchmark report to dictionary."""
        return {
            "report_id": self.report_id,
            "project_name": self.project_name,
            "architecture_type": self.architecture_type,
            "architecture_confidence": round(self.architecture_confidence, 4),
            "quality_score": round(self.quality_score, 2),
            "technical_debt_level": self.technical_debt_level,
            "transformation_readiness": self.transformation_readiness,
            "timestamp": self.timestamp,
            "project_profile": self.project_profile.to_dict(),
            "fingerprint": self.fingerprint.to_dict(),
            "quality_metrics": self.quality_metrics.to_dict(),
            "debt_report": self.debt_report.to_dict()
        }


class MobileBenchmarkEngine:
    """
    Facade: MobileBenchmarkEngine

    Responsibilities:
        Executes multi-architecture benchmarking across any Flutter project repository.
        Combines FlutterProjectProfiler, ArchitectureFingerprintEngine, ProjectQualityAnalyzer, and TechnicalDebtScanner.
    """

    def __init__(
        self,
        profiler: Optional[FlutterProjectProfiler] = None,
        fingerprint_engine: Optional[ArchitectureFingerprintEngine] = None,
        quality_analyzer: Optional[ProjectQualityAnalyzer] = None,
        debt_scanner: Optional[TechnicalDebtScanner] = None
    ) -> None:
        self.profiler = profiler or FlutterProjectProfiler()
        self.fingerprint_engine = fingerprint_engine or ArchitectureFingerprintEngine()
        self.quality_analyzer = quality_analyzer or ProjectQualityAnalyzer()
        self.debt_scanner = debt_scanner or TechnicalDebtScanner()

    def benchmark_project(self, workspace_root: Path) -> BenchmarkReport:
        """
        Executes complete multi-architecture benchmark scan across workspace_root.

        Returns:
            BenchmarkReport consolidating profile, fingerprint, quality scores, debt report, and readiness level.
        """
        # 1. Profile Project
        profile = self.profiler.profile_project(workspace_root)

        # 2. Architecture Fingerprint
        fingerprint = self.fingerprint_engine.fingerprint_project(profile, workspace_root)

        # 3. Quality Metrics
        quality = self.quality_analyzer.analyze_quality(profile, fingerprint)

        # 4. Technical Debt Scan
        debt = self.debt_scanner.scan_technical_debt(workspace_root, profile, fingerprint)

        # Compute Technical Debt Level
        if debt.critical_count > 0 or debt.high_count >= 3:
            debt_level = "HIGH"
        elif debt.high_count > 0 or debt.medium_count >= 2:
            debt_level = "MEDIUM"
        else:
            debt_level = "LOW"

        # Compute Transformation Readiness Level (HIGH, MEDIUM, LOW)
        if fingerprint.confidence_score >= 0.70 and quality.overall_benchmark_score >= 70.0 and debt_level != "HIGH":
            readiness = "HIGH"
        elif fingerprint.confidence_score >= 0.50 and quality.overall_benchmark_score >= 50.0:
            readiness = "MEDIUM"
        else:
            readiness = "LOW"

        return BenchmarkReport(
            project_name=profile.project_name,
            architecture_type=fingerprint.architecture_type,
            architecture_confidence=fingerprint.confidence_score,
            quality_score=quality.overall_benchmark_score,
            technical_debt_level=debt_level,
            transformation_readiness=readiness,
            project_profile=profile,
            fingerprint=fingerprint,
            quality_metrics=quality,
            debt_report=debt
        )
