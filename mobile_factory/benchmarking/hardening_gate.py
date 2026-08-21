"""
Project Hardening Gate (v1.0.0)
Evaluates project understanding, architecture confidence, risk level, and transformation readiness before any transformation plan.
"""

from __future__ import annotations
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, Any, List
from mobile_factory.benchmarking.benchmark_engine import BenchmarkReport


@dataclass
class HardeningResult:
    """Represents the gating evaluation outcome prior to execution."""
    status: str  # READY, WARNING, BLOCKED
    readiness_score: float = 1.0
    risk_level: str = "LOW"  # LOW, MEDIUM, HIGH, CRITICAL
    gating_reasons: List[str] = field(default_factory=list)
    gate_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Serializes hardening result to dictionary."""
        return {
            "gate_id": self.gate_id,
            "status": self.status,
            "readiness_score": round(self.readiness_score, 4),
            "risk_level": self.risk_level,
            "gating_reasons": self.gating_reasons,
            "timestamp": self.timestamp
        }


class ProjectHardeningGate:
    """Hardening gate component evaluating benchmark metrics prior to transformation planning."""

    def evaluate_hardening(self, report: BenchmarkReport) -> HardeningResult:
        """
        Evaluates project benchmark report for readiness.

        Returns:
            HardeningResult (READY, WARNING, or BLOCKED).
        """
        reasons: List[str] = []
        readiness_score = report.architecture_confidence

        # 1. Check project file count
        if report.project_profile.dart_files_count == 0:
            reasons.append("Project contains 0 Dart source files.")
            return HardeningResult(
                status="BLOCKED",
                readiness_score=0.0,
                risk_level="CRITICAL",
                gating_reasons=reasons
            )

        # 2. Check architecture confidence
        if report.architecture_confidence < 0.40:
            reasons.append(f"Architecture detection confidence is critically low ({report.architecture_confidence:.2f}).")
            return HardeningResult(
                status="BLOCKED",
                readiness_score=report.architecture_confidence,
                risk_level="HIGH",
                gating_reasons=reasons
            )

        # 3. Check technical debt level
        if report.technical_debt_level == "HIGH":
            reasons.append("High technical debt detected (multiple critical/high boundary violations).")

        # 4. Check quality score
        if report.quality_score < 60.0:
            reasons.append(f"Project quality score ({report.quality_score:.1f}/100) is below safety threshold.")

        if report.technical_debt_level == "HIGH" or report.quality_score < 60.0:
            status = "WARNING"
            risk_level = "MEDIUM"
        else:
            status = "READY"
            risk_level = "LOW"

        return HardeningResult(
            status=status,
            readiness_score=readiness_score,
            risk_level=risk_level,
            gating_reasons=reasons
        )
