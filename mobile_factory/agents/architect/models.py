"""
Architecture Analysis Domain Models (v1.0.0)
Defines strongly typed findings, recommendations, analysis requests, results, and reports for the Flutter Architect Agent.
"""

from __future__ import annotations
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional


@dataclass
class ArchitectureFinding:
    """Represents a specific architectural finding or rule violation."""
    rule_id: str
    severity: str  # ERROR, WARNING, INFO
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
class ArchitectureRecommendation:
    """Represents an actionable recommendation to improve codebase architecture."""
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
class ArchitectureAnalysisRequest:
    """Represents a request sent to FlutterArchitectAgent to analyze a project architecture."""
    project_name: str
    target_architecture: str = "CLEAN_ARCHITECTURE"
    analysis_options: Dict[str, Any] = field(default_factory=dict)
    request_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        """Serializes request to dictionary."""
        return {
            "request_id": self.request_id,
            "project_name": self.project_name,
            "target_architecture": self.target_architecture,
            "analysis_options": self.analysis_options
        }


@dataclass
class ArchitectureAnalysisResult:
    """Represents the complete result emitted by FlutterArchitectAgent."""
    architecture_type: str
    confidence: float
    findings: List[ArchitectureFinding] = field(default_factory=list)
    recommendations: List[ArchitectureRecommendation] = field(default_factory=list)
    layer_distribution: Dict[str, int] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes analysis result to dictionary."""
        return {
            "architecture_type": self.architecture_type,
            "confidence": round(self.confidence, 4),
            "findings_count": len(self.findings),
            "recommendations_count": len(self.recommendations),
            "findings": [f.to_dict() for f in self.findings],
            "recommendations": [r.to_dict() for r in self.recommendations],
            "layer_distribution": self.layer_distribution
        }


@dataclass
class ArchitectureReport:
    """Executive architectural analysis report aggregating results and decision history."""
    project_name: str
    analysis_result: ArchitectureAnalysisResult
    summary: str = ""
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Serializes report to dictionary."""
        return {
            "project_name": self.project_name,
            "summary": self.summary,
            "timestamp": self.timestamp,
            "analysis_result": self.analysis_result.to_dict()
        }
