import uuid
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

@dataclass
class SystemRecommendation:
    recommendation_id: str
    category: str  # agent, workflow, prompt, architecture
    issue: str
    recommendation: str
    impact: str = "MEDIUM"  # LOW, MEDIUM, HIGH

class RecommendationEngine:
    """
    Generates actionable system optimization recommendations based on failure reports and performance scores.
    """
    def generate_recommendations(self, failed_tasks_count: int, avg_latency_ms: float) -> List[SystemRecommendation]:
        recs = []
        if failed_tasks_count > 0:
            recs.append(SystemRecommendation(
                recommendation_id=f"rec_{uuid.uuid4().hex[:8]}",
                category="agent",
                issue=f"Detected {failed_tasks_count} task failure(s) in execution queue.",
                recommendation="Upgrade Backend & QA Agent prompt templates with explicit error handling rules.",
                impact="HIGH"
            ))

        if avg_latency_ms > 2500.0:
            recs.append(SystemRecommendation(
                recommendation_id=f"rec_{uuid.uuid4().hex[:8]}",
                category="workflow",
                issue=f"High average pipeline latency ({avg_latency_ms}ms).",
                recommendation="Parallelize independent DAG tasks in WorkflowOptimizer.",
                impact="MEDIUM"
            ))

        return recs
