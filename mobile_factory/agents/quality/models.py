"""
Quality Analysis Domain Models (v1.0.0)
Defines strongly typed findings, recommendations, scores, analysis requests, results, and reports for the Flutter Quality Agent.
"""

from __future__ import annotations
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional


@dataclass
class QualityFinding:
    """Represents a specific code quality defect or rule violation."""
    rule_id: str
    severity: str  # CRITICAL, ERROR, WARNING, INFO
    message: str
    affected_components: List[str] = field(default_factory=list)
    evidence: List[str] = field(default_factory=list)
    finding_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        """Serializes finding to dictionary."""
        return {
            "finding_id": self.finding_id,
            "rule_id": self.rule_id,
            "severity": self.severity,
            "message": self.message,
            "affected_components": self.affected_components,
            "evidence": self.evidence
        }


@dataclass
class QualityRecommendation:
    """Represents an actionable recommendation to improve codebase quality."""
    title: str
    description: str
    priority: str  # HIGH, MEDIUM, LOW
    target_components: List[str] = field(default_factory=list)
    recommendation_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        """Serializes recommendation to dictionary."""
        return {
            "recommendation_id": self.recommendation_id,
            "title": self.title,
            "description": self.description,
            "priority": self.priority,
            "target_components": self.target_components
        }


@dataclass
class QualityScore:
    """Represents normalized quality metrics (0.0 to 1.0)."""
    architecture_score: float = 1.0
    maintainability_score: float = 1.0
    dependency_health_score: float = 1.0
    flutter_practice_score: float = 1.0
    overall_score: float = 1.0

    def to_dict(self) -> Dict[str, Any]:
        """Serializes quality score to dictionary."""
        return {
            "architecture": round(self.architecture_score, 4),
            "maintainability": round(self.maintainability_score, 4),
            "dependencies": round(self.dependency_health_score, 4),
            "flutter_practices": round(self.flutter_practice_score, 4),
            "overall": round(self.overall_score, 4)
        }


@dataclass
class QualityAnalysisRequest:
    """Represents a request sent to FlutterQualityAgent to analyze codebase quality."""
    project_name: str
    analysis_options: Dict[str, Any] = field(default_factory=dict)
    request_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        """Serializes request to dictionary."""
        return {
            "request_id": self.request_id,
            "project_name": self.project_name,
            "analysis_options": self.analysis_options
        }


@dataclass
class QualityAnalysisResult:
    """Represents the complete result emitted by FlutterQualityAgent."""
    scores: QualityScore
    findings: List[QualityFinding] = field(default_factory=list)
    recommendations: List[QualityRecommendation] = field(default_factory=list)
    metrics: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes quality analysis result to dictionary."""
        return {
            "scores": self.scores.to_dict(),
            "findings_count": len(self.findings),
            "recommendations_count": len(self.recommendations),
            "findings": [f.to_dict() for f in self.findings],
            "recommendations": [r.to_dict() for r in self.recommendations],
            "metrics": self.metrics
        }


@dataclass
class QualityReport:
    """Executive code quality report aggregating results and summary metrics."""
    project_name: str
    quality_result: QualityAnalysisResult
    summary: str = ""
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Serializes report to dictionary."""
        return {
            "project_name": self.project_name,
            "summary": self.summary,
            "timestamp": self.timestamp,
            "quality_result": self.quality_result.to_dict()
        }
