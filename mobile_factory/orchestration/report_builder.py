"""
Intelligence Report Builder Engine (v1.0.0)
Assembles multi-agent analysis results into executive EngineeringIntelligenceReport objects.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from mobile_factory.orchestration.aggregator import UnifiedAnalysisResult
from mobile_factory.orchestration.consensus_engine import ConsensusDecision
from mobile_factory.orchestration.priority_evaluator import PriorityEvaluator


@dataclass
class EngineeringIntelligenceReport:
    """Master Engineering Intelligence Report consolidating multi-agent findings, consensus decisions, and priority recommendations."""
    project_name: str
    architecture_summary: Dict[str, Any] = field(default_factory=dict)
    quality_summary: Dict[str, Any] = field(default_factory=dict)
    consensus_decisions: List[ConsensusDecision] = field(default_factory=list)
    ranked_recommendations: List[Dict[str, Any]] = field(default_factory=list)
    conflicting_opinions: List[Dict[str, Any]] = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Serializes report to dictionary."""
        return {
            "project_name": self.project_name,
            "timestamp": self.timestamp,
            "architecture_summary": self.architecture_summary,
            "quality_summary": self.quality_summary,
            "consensus_decisions_count": len(self.consensus_decisions),
            "consensus_decisions": [c.to_dict() for c in self.consensus_decisions],
            "ranked_recommendations_count": len(self.ranked_recommendations),
            "ranked_recommendations": self.ranked_recommendations,
            "conflicting_opinions": self.conflicting_opinions
        }


class IntelligenceReportBuilder:
    """Builder component generating comprehensive EngineeringIntelligenceReports."""

    def __init__(self, priority_evaluator: Optional[PriorityEvaluator] = None) -> None:
        self.priority_evaluator = priority_evaluator or PriorityEvaluator()

    def build_report(
        self,
        unified_result: UnifiedAnalysisResult,
        consensus_decisions: List[ConsensusDecision]
    ) -> EngineeringIntelligenceReport:
        """Constructs an EngineeringIntelligenceReport from multi-agent results and consensus decisions."""
        ranked_recs = self.priority_evaluator.rank_recommendations(unified_result.all_recommendations)

        conflicts: List[Dict[str, Any]] = []
        for dec in consensus_decisions:
            if dec.agreement_status == "CONFLICT_RESOLVED":
                conflicts.append({
                    "decision_id": dec.decision_id,
                    "resolution": dec.unified_action,
                    "reasoning": dec.reasoning
                })

        arch_summary = {
            "type": unified_result.architecture_result.get("architecture_type", "UNKNOWN"),
            "confidence": unified_result.architecture_result.get("confidence", 0.0),
            "findings_count": len(unified_result.architecture_result.get("findings", []))
        }

        qual_summary = {
            "overall_score": unified_result.quality_result.get("overall_score", 1.0),
            "scores": unified_result.quality_result.get("scores", {}),
            "findings_count": len(unified_result.quality_result.get("findings", []))
        }

        return EngineeringIntelligenceReport(
            project_name=unified_result.project_name,
            architecture_summary=arch_summary,
            quality_summary=qual_summary,
            consensus_decisions=consensus_decisions,
            ranked_recommendations=ranked_recs,
            conflicting_opinions=conflicts
        )
