"""
Software Council Models (v1.0.0)
Defines AgentRole enum, AgentOpinion, EngineeringDecision, CouncilReport, and ReviewReport.
"""

from __future__ import annotations
import uuid
from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional


class AgentRole(str, Enum):
    """Supported specialized engineering agent roles."""
    SOFTWARE_ARCHITECT = "SOFTWARE_ARCHITECT"
    BACKEND_ENGINEER = "BACKEND_ENGINEER"
    FRONTEND_ENGINEER = "FRONTEND_ENGINEER"
    MOBILE_ENGINEER = "MOBILE_ENGINEER"
    DATABASE_ARCHITECT = "DATABASE_ARCHITECT"
    SECURITY_ENGINEER = "SECURITY_ENGINEER"
    DEVOPS_ENGINEER = "DEVOPS_ENGINEER"
    AI_ENGINEER = "AI_ENGINEER"
    QA_ENGINEER = "QA_ENGINEER"
    PERFORMANCE_ENGINEER = "PERFORMANCE_ENGINEER"


@dataclass
class AgentOpinion:
    """Opinion and analysis emitted by a specialized engineering agent."""
    agent_name: str
    role: AgentRole
    analysis: str
    recommendations: List[str] = field(default_factory=list)
    confidence_score: float = 1.0  # 0.0 to 1.0
    risks: List[str] = field(default_factory=list)
    proposed_solution: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "agent_name": self.agent_name,
            "role": self.role.value if isinstance(self.role, AgentRole) else str(self.role),
            "analysis": self.analysis,
            "recommendations": self.recommendations,
            "confidence_score": self.confidence_score,
            "risks": self.risks,
            "proposed_solution": self.proposed_solution
        }


@dataclass
class EngineeringDecision:
    """Final decision reached by the Multi-Agent Engineering Council."""
    decision_id: str
    topic: str
    opinions: List[AgentOpinion] = field(default_factory=list)
    selected_solution: str = ""
    rejected_options: List[str] = field(default_factory=list)
    reasoning: str = ""
    confidence: float = 1.0
    approval_status: str = "APPROVED"  # APPROVED, BLOCKED, REJECTED

    def to_dict(self) -> Dict[str, Any]:
        return {
            "decision_id": self.decision_id,
            "topic": self.topic,
            "selected_solution": self.selected_solution,
            "rejected_options": self.rejected_options,
            "reasoning": self.reasoning,
            "confidence": self.confidence,
            "approval_status": self.approval_status,
            "opinions_count": len(self.opinions)
        }


@dataclass
class CouncilReport:
    """Master Council Report summarizing multi-agent debate and final decisions."""
    project_name: str
    participating_agents: List[str] = field(default_factory=list)
    decisions: List[EngineeringDecision] = field(default_factory=list)
    architecture_alignment: str = "ALIGNED"
    risk_summary: List[str] = field(default_factory=list)
    final_recommendation: str = "PROCEED WITH GENERATION"
    generated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "project_name": self.project_name,
            "participating_agents": self.participating_agents,
            "decisions_count": len(self.decisions),
            "architecture_alignment": self.architecture_alignment,
            "risk_summary": self.risk_summary,
            "final_recommendation": self.final_recommendation,
            "generated_at": self.generated_at
        }


@dataclass
class ReviewReport:
    """Report produced by AutonomousEngineeringReviewEngine."""
    project_name: str
    code_quality_score: float = 100.0
    architecture_score: float = 100.0
    security_score: float = 100.0
    performance_score: float = 100.0
    maintainability_score: float = 100.0
    findings: List[str] = field(default_factory=list)
    passed: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return {
            "project_name": self.project_name,
            "code_quality_score": self.code_quality_score,
            "architecture_score": self.architecture_score,
            "security_score": self.security_score,
            "performance_score": self.performance_score,
            "maintainability_score": self.maintainability_score,
            "findings_count": len(self.findings),
            "passed": self.passed
        }
