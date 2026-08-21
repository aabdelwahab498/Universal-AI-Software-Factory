"""
Agent Result Aggregation Engine (v1.0.0)
Collects findings, recommendations, and decisions from multiple AI Agents into UnifiedAnalysisResult objects.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from mobile_factory.agents.protocol import AgentResponse


@dataclass
class UnifiedAnalysisResult:
    """Aggregated analysis container consolidating outputs from all executed agents."""
    project_name: str
    agent_responses: List[AgentResponse] = field(default_factory=list)
    architecture_result: Dict[str, Any] = field(default_factory=dict)
    quality_result: Dict[str, Any] = field(default_factory=dict)
    all_findings: List[Dict[str, Any]] = field(default_factory=list)
    all_recommendations: List[Dict[str, Any]] = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Serializes unified analysis result to dictionary."""
        return {
            "project_name": self.project_name,
            "agent_responses_count": len(self.agent_responses),
            "architecture_result": self.architecture_result,
            "quality_result": self.quality_result,
            "all_findings_count": len(self.all_findings),
            "all_recommendations_count": len(self.all_recommendations),
            "all_findings": self.all_findings,
            "all_recommendations": self.all_recommendations,
            "timestamp": self.timestamp
        }


class AgentResultAggregator:
    """Aggregator engine combining multi-agent responses into a UnifiedAnalysisResult."""

    def aggregate(self, project_name: str, responses: List[AgentResponse]) -> UnifiedAnalysisResult:
        """Aggregates multiple AgentResponse payloads into a single UnifiedAnalysisResult."""
        arch_res: Dict[str, Any] = {}
        qual_res: Dict[str, Any] = {}
        findings: List[Dict[str, Any]] = []
        recs: List[Dict[str, Any]] = []

        for resp in responses:
            payload = resp.result_payload
            action = payload.get("action", "")

            if "architecture_type" in payload:
                arch_res = payload
            elif "overall_score" in payload or "scores" in payload:
                qual_res = payload

            if "findings" in payload:
                findings.extend(payload["findings"])
            if "recommendations" in payload:
                recs.extend(payload["recommendations"])

        return UnifiedAnalysisResult(
            project_name=project_name,
            agent_responses=responses,
            architecture_result=arch_res,
            quality_result=qual_res,
            all_findings=findings,
            all_recommendations=recs
        )
