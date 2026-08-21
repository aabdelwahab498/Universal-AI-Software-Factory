"""
Feedback Engine (v1.0.0)
Accepts operational feedback signals from Verification Engine, Digital Twin,
Governance, Business Intelligence, Software Council, and Developers to refine knowledge confidence.
"""

from __future__ import annotations
import uuid
import time
from typing import Dict, Any, List, Optional
from mobile_factory.knowledge_engine.models import LearningFeedback, KnowledgeNode
from mobile_factory.knowledge_engine.learning_engine import LearningEngine


class FeedbackEngine:
    """
    Ingests multi-source feedback signals and dispatches learning updates.
    """

    def __init__(self, learning_engine: Optional[LearningEngine] = None) -> None:
        self.learning_engine = learning_engine or LearningEngine()
        self.feedback_history: List[LearningFeedback] = []

    def submit_feedback(
        self,
        source_component: str,
        target_node_id: str,
        score: float,  # -1.0 to +1.0
        comment: str = "",
        node: Optional[KnowledgeNode] = None
    ) -> LearningFeedback:
        """
        Submits feedback signal and updates knowledge engine weights.
        """
        fb = LearningFeedback(
            feedback_id=f"fb_{uuid.uuid4().hex[:8]}",
            source_component=source_component,
            target_node_id=target_node_id,
            feedback_score=score,
            comment=comment,
            timestamp=time.time()
        )
        self.feedback_history.append(fb)
        self.learning_engine.process_feedback(fb, node=node)
        return fb

    def list_recent_feedback(self, limit: int = 10) -> List[LearningFeedback]:
        return self.feedback_history[-limit:]
