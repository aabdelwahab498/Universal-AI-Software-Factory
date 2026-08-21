# factory-runtime/intelligence/decision_memory.py
"""Decision Memory - Structured ADR Decision Tracking with Confidence Scoring & Impact Analysis."""

from __future__ import annotations
import uuid
import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from .persistent_memory import PersistentIntelligenceMemory


@dataclass
class DecisionRecordDTO:
    decision_id: str
    project_id: str
    decision_name: str
    reason: str
    alternative_options: List[str]
    chosen_solution: str
    confidence_score: float  # 0.0 to 1.0
    impact: str  # HIGH, MEDIUM, LOW
    created_at: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "decision_id": self.decision_id,
            "project_id": self.project_id,
            "decision_name": self.decision_name,
            "reason": self.reason,
            "alternative_options": self.alternative_options,
            "chosen_solution": self.chosen_solution,
            "confidence_score": round(self.confidence_score, 2),
            "impact": self.impact,
            "created_at": self.created_at
        }


class DecisionMemoryManager:
    """Manages structured decision records (ADRs) with confidence scores and impact ratings."""

    def __init__(self, memory: Optional[PersistentIntelligenceMemory] = None) -> None:
        self.memory = memory or PersistentIntelligenceMemory()

    def record_decision(
        self,
        project_id: str,
        decision_name: str,
        reason: str,
        alternative_options: List[str],
        chosen_solution: str,
        confidence_score: float = 0.85,
        impact: str = "HIGH"
    ) -> DecisionRecordDTO:
        dec_id = f"adr-{uuid.uuid4().hex[:8]}"

        content = {
            "decision_id": dec_id,
            "reason": reason,
            "alternative_options": alternative_options,
            "chosen_solution": chosen_solution,
            "confidence_score": confidence_score,
            "impact": impact
        }

        # Store in persistent memory under DECISION category
        self.memory.save_record(
            category="DECISION",
            project_id=project_id,
            key_concept=decision_name,
            content=content,
            tags=["adr", decision_name.lower(), impact.lower()],
            relevance_weight=confidence_score
        )

        return DecisionRecordDTO(
            decision_id=dec_id,
            project_id=project_id,
            decision_name=decision_name,
            reason=reason,
            alternative_options=alternative_options,
            chosen_solution=chosen_solution,
            confidence_score=confidence_score,
            impact=impact
        )

    def get_decisions_for_project(self, project_id: str) -> List[DecisionRecordDTO]:
        records = self.memory.query_memory("", category="DECISION", project_id=project_id, limit=50)
        results: List[DecisionRecordDTO] = []
        for r in records:
            c = r.content
            results.append(DecisionRecordDTO(
                decision_id=c.get("decision_id", r.record_id),
                project_id=r.project_id,
                decision_name=r.key_concept,
                reason=c.get("reason", ""),
                alternative_options=c.get("alternative_options", []),
                chosen_solution=c.get("chosen_solution", ""),
                confidence_score=float(c.get("confidence_score", 0.85)),
                impact=c.get("impact", "MEDIUM"),
                created_at=r.created_at
            ))
        return results
