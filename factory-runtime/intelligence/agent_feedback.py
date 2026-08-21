# factory-runtime/intelligence/agent_feedback.py
"""Agent Self-Improvement Loop - Post-Execution Evaluation & Feedback Storage."""

from __future__ import annotations
import uuid
import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from .persistent_memory import PersistentIntelligenceMemory


@dataclass
class AgentFeedbackEvaluation:
    eval_id: str
    execution_id: str
    project_id: str
    agent_name: str
    success: bool
    quality_score: float  # 0.0 to 100.0
    duration_seconds: float
    estimated_cost_usd: float
    what_worked: List[str]
    what_failed: List[str]
    improvement_recommendations: List[str]
    created_at: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "eval_id": self.eval_id,
            "execution_id": self.execution_id,
            "project_id": self.project_id,
            "agent_name": self.agent_name,
            "success": self.success,
            "quality_score": round(self.quality_score, 1),
            "duration_seconds": round(self.duration_seconds, 2),
            "estimated_cost_usd": round(self.estimated_cost_usd, 6),
            "what_worked": self.what_worked,
            "what_failed": self.what_failed,
            "improvement_recommendations": self.improvement_recommendations,
            "created_at": self.created_at
        }


class AgentSelfImprovementLoop:
    """Evaluates job execution telemetry and records self-improvement lessons for future project runs."""

    def __init__(self, memory: Optional[PersistentIntelligenceMemory] = None) -> None:
        self.memory = memory or PersistentIntelligenceMemory()

    def evaluate_execution_run(
        self,
        execution_id: str,
        project_id: str,
        agent_name: str,
        success: bool,
        duration: float,
        cost_usd: float = 0.001,
        error_message: Optional[str] = None
    ) -> AgentFeedbackEvaluation:
        eval_id = f"eval-{uuid.uuid4().hex[:8]}"

        what_worked: List[str] = []
        what_failed: List[str] = []
        recommendations: List[str] = []

        if success:
            quality = 95.0
            what_worked.append(f"Agent '{agent_name}' completed task cleanly in {round(duration, 2)}s.")
            recommendations.append(f"Reuse prompt context structure for '{agent_name}'.")
        else:
            quality = 40.0
            what_failed.append(f"Agent '{agent_name}' failed with error: {error_message}")
            recommendations.append(f"Increase max retries or lower temperature for '{agent_name}'.")

            # Save failure pattern into memory
            self.memory.save_record(
                category="FAILURE",
                project_id=project_id,
                key_concept=f"Failure in {agent_name}",
                content={"error": error_message, "agent_name": agent_name},
                tags=["failure", agent_name.lower()]
            )

        feedback = AgentFeedbackEvaluation(
            eval_id=eval_id,
            execution_id=execution_id,
            project_id=project_id,
            agent_name=agent_name,
            success=success,
            quality_score=quality,
            duration_seconds=duration,
            estimated_cost_usd=cost_usd,
            what_worked=what_worked,
            what_failed=what_failed,
            improvement_recommendations=recommendations
        )

        # Store feedback evaluation in persistent memory under PATTERN/KNOWLEDGE
        self.memory.save_record(
            category="PATTERN",
            project_id=project_id,
            key_concept=f"Feedback for {agent_name}",
            content=feedback.to_dict(),
            tags=["feedback", agent_name.lower()]
        )

        return feedback
