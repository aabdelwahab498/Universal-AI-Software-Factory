"""
Quality Metrics Engine (v1.0.0)
Computes quantitative quality metrics: Architecture Health, Maintainability, Dependency Quality, Coupling, and Complexity Scores.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, Any, Optional
from mobile_factory.benchmarking.project_profiler import FlutterProjectProfile
from mobile_factory.benchmarking.architecture_fingerprint import ArchitectureFingerprint


@dataclass
class QualityMetricsReport:
    """Quantitative quality metrics report detailing scores from 0 to 100."""
    architecture_score: float = 85.0
    maintainability_score: float = 80.0
    dependency_quality_score: float = 90.0
    coupling_score: float = 85.0
    complexity_score: float = 80.0
    overall_benchmark_score: float = 84.0

    def to_dict(self) -> Dict[str, Any]:
        """Serializes quality metrics report to dictionary."""
        return {
            "architecture_score": round(self.architecture_score, 2),
            "maintainability_score": round(self.maintainability_score, 2),
            "dependency_quality_score": round(self.dependency_quality_score, 2),
            "coupling_score": round(self.coupling_score, 2),
            "complexity_score": round(self.complexity_score, 2),
            "overall_benchmark_score": round(self.overall_benchmark_score, 2)
        }


class ProjectQualityAnalyzer:
    """Quality analyzer computing normalized quality metrics across 5 dimensions."""

    def analyze_quality(
        self,
        profile: FlutterProjectProfile,
        fingerprint: ArchitectureFingerprint
    ) -> QualityMetricsReport:
        """
        Computes 5 quality scores and an overall benchmark score.

        Returns:
            QualityMetricsReport detailing numerical scores.
        """
        # 1. Architecture Health Score
        if fingerprint.architecture_type in ["CLEAN_ARCHITECTURE", "BLOC"]:
            arch_score = 90.0 * fingerprint.confidence_score
        elif fingerprint.architecture_type in ["MVVM", "FEATURE_FIRST"]:
            arch_score = 80.0 * fingerprint.confidence_score
        else:
            arch_score = 45.0

        # 2. Dependency Quality Score
        dep_count = len(profile.dependencies)
        if dep_count == 0:
            dep_score = 95.0
        elif dep_count < 15:
            dep_score = 90.0
        elif dep_count < 30:
            dep_score = 75.0
        else:
            dep_score = 55.0

        # 3. Maintainability Score
        loc = profile.total_lines_of_code
        file_count = profile.dart_files_count or 1
        avg_loc_per_file = loc / file_count

        if avg_loc_per_file < 150:
            maint_score = 92.0
        elif avg_loc_per_file < 300:
            maint_score = 80.0
        else:
            maint_score = 60.0

        # 4. Coupling Score
        if fingerprint.architecture_type == "CLEAN_ARCHITECTURE":
            coupling_score = 90.0
        elif fingerprint.architecture_type in ["BLOC", "MVVM"]:
            coupling_score = 82.0
        else:
            coupling_score = 50.0

        # 5. Complexity Score (inversed scale: 100 - profile.complexity)
        comp_score = max(30.0, 100.0 - (profile.complexity_score * 0.5))

        overall = (arch_score * 0.30) + (maint_score * 0.25) + (dep_score * 0.15) + (coupling_score * 0.15) + (comp_score * 0.15)

        return QualityMetricsReport(
            architecture_score=min(100.0, arch_score),
            maintainability_score=min(100.0, maint_score),
            dependency_quality_score=min(100.0, dep_score),
            coupling_score=min(100.0, coupling_score),
            complexity_score=min(100.0, comp_score),
            overall_benchmark_score=min(100.0, overall)
        )
