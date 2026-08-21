# factory-runtime/orchestration/quality_governance.py
"""Quality Governance Loop - Post-Project Retrospective Analysis & Intelligence Feedback Injection."""

from __future__ import annotations
import uuid
import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from intelligence.persistent_memory import PersistentIntelligenceMemory


@dataclass
class RetrospectiveMetrics:
    project_id: str
    total_tasks: int
    completed_tasks: int
    failed_tasks: int
    success_rate: float
    agent_performances: Dict[str, float]
    decision_quality_score: float
    identified_improvements: List[str]
    created_at: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "project_id": self.project_id,
            "total_tasks": self.total_tasks,
            "completed_tasks": self.completed_tasks,
            "failed_tasks": self.failed_tasks,
            "success_rate": round(self.success_rate, 2),
            "agent_performances": self.agent_performances,
            "decision_quality_score": round(self.decision_quality_score, 1),
            "identified_improvements": self.identified_improvements,
            "created_at": self.created_at
        }


class QualityGovernanceLoop:
    """Post-project governance engine evaluating retrospective metrics and saving lessons into memory."""

    def __init__(self, memory: Optional[PersistentIntelligenceMemory] = None) -> None:
        self.memory = memory or PersistentIntelligenceMemory()

    def evaluate_project_retrospective(
        self,
        project_id: str,
        tasks_summary: List[Dict[str, Any]]
    ) -> RetrospectiveMetrics:
        total = len(tasks_summary)
        completed = sum(1 for t in tasks_summary if t.get("state") == "COMPLETED")
        failed = sum(1 for t in tasks_summary if t.get("state") == "FAILED")
        success_rate = (completed / total * 100.0) if total > 0 else 0.0

        agent_perf: Dict[str, float] = {}
        improvements: List[str] = []

        for t in tasks_summary:
            role = t.get("assigned_role", "unknown")
            if role not in agent_perf:
                agent_perf[role] = 100.0 if t.get("state") == "COMPLETED" else 50.0

        if failed > 0:
            improvements.append(f"Investigate {failed} failed tasks for project {project_id}.")
            improvements.append("Increase validation retries for backend code generation.")
        else:
            improvements.append(f"Successful project completion ({total}/{total} tasks). Store workflow pattern.")

        retro = RetrospectiveMetrics(
            project_id=project_id,
            total_tasks=total,
            completed_tasks=completed,
            failed_tasks=failed,
            success_rate=success_rate,
            agent_performances=agent_perf,
            decision_quality_score=92.5 if failed == 0 else 75.0,
            identified_improvements=improvements
        )

        # Store retrospective in persistent memory
        self.memory.save_record(
            category="PATTERN",
            project_id=project_id,
            key_concept=f"Retrospective for {project_id}",
            content=retro.to_dict(),
            tags=["retrospective", "quality", "governance"]
        )

        return retro
