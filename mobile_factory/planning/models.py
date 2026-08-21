"""
Transformation Planning Models (v1.0.0)
Defines strongly typed change requests, steps, affected components, risk assessments, validation requirements, rollback strategies, and transformation plans.
"""

from __future__ import annotations
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional


@dataclass
class AffectedComponent:
    """Represents a component or file affected by a proposed transformation."""
    component_name: str
    file_path: str = ""
    layer: str = "UNKNOWN"
    impact_type: str = "MODIFIED"  # MODIFIED, CREATED, DELETED

    def to_dict(self) -> Dict[str, Any]:
        """Serializes affected component to dictionary."""
        return {
            "component_name": self.component_name,
            "file_path": self.file_path,
            "layer": self.layer,
            "impact_type": self.impact_type
        }


@dataclass
class RiskAssessment:
    """Represents the risk evaluation metrics for a proposed transformation plan."""
    risk_level: str  # CRITICAL, HIGH, MEDIUM, LOW
    risk_score: float  # 0.0 to 1.0
    risk_factors: List[str] = field(default_factory=list)
    mitigations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes risk assessment to dictionary."""
        return {
            "risk_level": self.risk_level,
            "risk_score": round(self.risk_score, 4),
            "risk_factors": self.risk_factors,
            "mitigations": self.mitigations
        }


@dataclass
class ValidationRequirement:
    """Represents a required verification step to execute after transformation."""
    step_name: str
    description: str
    validation_type: str  # COMPILATION, UNIT_TEST, WIDGET_TEST, GRAPH_VERIFICATION

    def to_dict(self) -> Dict[str, Any]:
        """Serializes validation requirement to dictionary."""
        return {
            "step_name": self.step_name,
            "description": self.description,
            "validation_type": self.validation_type
        }


@dataclass
class RollbackStrategy:
    """Represents a rollback plan outlining restoration steps and checkpoint isolation."""
    strategy_name: str
    isolation_level: str  # IN_MEMORY_CHECKPOINT, GIT_SNAPSHOT, BACKUP_COPY
    checkpoint_type: str
    restoration_steps: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes rollback strategy to dictionary."""
        return {
            "strategy_name": self.strategy_name,
            "isolation_level": self.isolation_level,
            "checkpoint_type": self.checkpoint_type,
            "restoration_steps": self.restoration_steps
        }


@dataclass
class ChangeStep:
    """Represents a discrete transformation step within a TransformationPlan."""
    title: str
    action_kind: str
    target_files: List[str] = field(default_factory=list)
    description: str = ""
    step_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        """Serializes change step to dictionary."""
        return {
            "step_id": self.step_id,
            "title": self.title,
            "action_kind": self.action_kind,
            "target_files": self.target_files,
            "description": self.description
        }


@dataclass
class ChangeRequest:
    """Represents a requested change derived from an engineering decision."""
    decision_id: str
    action_kind: str
    reasoning: str
    priority: str = "HIGH"
    request_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        """Serializes change request to dictionary."""
        return {
            "request_id": self.request_id,
            "decision_id": self.decision_id,
            "action_kind": self.action_kind,
            "reasoning": self.reasoning,
            "priority": self.priority
        }


@dataclass
class TransformationPlan:
    """Master structured transformation plan ready for future code generation engines."""
    project_name: str
    request: ChangeRequest
    steps: List[ChangeStep] = field(default_factory=list)
    affected_components: List[AffectedComponent] = field(default_factory=list)
    risk: Optional[RiskAssessment] = None
    validation_requirements: List[ValidationRequirement] = field(default_factory=list)
    rollback_strategy: Optional[RollbackStrategy] = None
    confidence: float = 1.0
    plan_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Serializes transformation plan to dictionary."""
        return {
            "plan_id": self.plan_id,
            "project_name": self.project_name,
            "timestamp": self.timestamp,
            "confidence": round(self.confidence, 4),
            "request": self.request.to_dict(),
            "steps_count": len(self.steps),
            "steps": [s.to_dict() for s in self.steps],
            "affected_components_count": len(self.affected_components),
            "affected_components": [c.to_dict() for c in self.affected_components],
            "risk": self.risk.to_dict() if self.risk else None,
            "validation_requirements": [v.to_dict() for v in self.validation_requirements],
            "rollback_strategy": self.rollback_strategy.to_dict() if self.rollback_strategy else None
        }
