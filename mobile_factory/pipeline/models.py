"""
Pipeline Domain Models & State Machine (v1.0.0)
Defines PipelineState enum, PipelineExecutionContext, and FactoryExecutionReport models.
"""

from __future__ import annotations
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Dict, Any, List, Optional
from mobile_factory.models import MobileProjectProfile, SemanticProjectModel
from mobile_factory.planning.models import TransformationPlan
from mobile_factory.generation.models import GenerationResult
from mobile_factory.validation.models import ValidationGateResult
from mobile_factory.execution.models import ExecutionResult


class PipelineState(str, Enum):
    """Pipeline state machine enumeration."""
    CREATED = "CREATED"
    DISCOVERING = "DISCOVERING"
    PROFILING = "PROFILING"
    FINGERPRINTING = "FINGERPRINTING"
    BENCHMARKING = "BENCHMARKING"
    HARDENING_GATING = "HARDENING_GATING"
    ANALYZING = "ANALYZING"
    EVALUATING = "EVALUATING"
    PLANNING = "PLANNING"
    GENERATING = "GENERATING"
    VALIDATING = "VALIDATING"
    EXECUTING = "EXECUTING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    ROLLED_BACK = "ROLLED_BACK"


@dataclass
class PipelineExecutionContext:
    """Context object carrying execution state across pipeline stages."""
    project_name: str
    workspace_root: Path
    state: PipelineState = PipelineState.CREATED
    profile: Optional[MobileProjectProfile] = None
    benchmark_report: Optional[Dict[str, Any]] = None
    hardening_result: Optional[Dict[str, Any]] = None
    semantic_model: Optional[SemanticProjectModel] = None
    architect_report: Optional[Dict[str, Any]] = None
    quality_report: Optional[Dict[str, Any]] = None
    consensus_report: Optional[Dict[str, Any]] = None
    transformation_plan: Optional[TransformationPlan] = None
    generation_result: Optional[GenerationResult] = None
    validation_result: Optional[ValidationGateResult] = None
    execution_result: Optional[ExecutionResult] = None
    errors: List[str] = field(default_factory=list)
    context_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        """Serializes execution context to dictionary."""
        return {
            "context_id": self.context_id,
            "project_name": self.project_name,
            "workspace_root": str(self.workspace_root),
            "state": self.state.value,
            "has_profile": self.profile is not None,
            "has_benchmark": self.benchmark_report is not None,
            "has_hardening": self.hardening_result is not None,
            "has_semantic_model": self.semantic_model is not None,
            "has_plan": self.transformation_plan is not None,
            "has_generation": self.generation_result is not None,
            "has_validation": self.validation_result is not None,
            "has_execution": self.execution_result is not None,
            "errors": self.errors
        }


@dataclass
class FactoryExecutionReport:
    """Master report summarizing end-to-end Mobile Factory execution."""
    project_name: str
    pipeline_status: str  # COMPLETED, FAILED, ROLLED_BACK
    confidence_score: float = 1.0
    detected_issues: List[Dict[str, Any]] = field(default_factory=list)
    decisions_generated: List[Dict[str, Any]] = field(default_factory=list)
    transformations_applied: List[str] = field(default_factory=list)
    validation_status: str = "UNKNOWN"
    delivery_status: str = "UNKNOWN"
    delivery_package: Dict[str, Any] = field(default_factory=dict)
    report_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Serializes execution report to dictionary."""
        return {
            "report_id": self.report_id,
            "project_name": self.project_name,
            "pipeline_status": self.pipeline_status,
            "confidence_score": round(self.confidence_score, 4),
            "timestamp": self.timestamp,
            "detected_issues_count": len(self.detected_issues),
            "detected_issues": self.detected_issues,
            "decisions_generated": self.decisions_generated,
            "transformations_applied_count": len(self.transformations_applied),
            "transformations_applied": self.transformations_applied,
            "validation_status": self.validation_status,
            "delivery_status": self.delivery_status,
            "delivery_package": self.delivery_package
        }
