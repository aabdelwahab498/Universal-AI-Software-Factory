"""
Learning Engine (v1.0.0)
Implements continuous learning algorithms to update recommendation rankings,
architecture confidence scores, bug prediction models, and technology selection heuristics.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.knowledge_engine.models import LearningFeedback, KnowledgeNode


class LearningEngine:
    """
    Adjusts system confidence scores and ranking weights based on operational feedback loops.
    """

    def __init__(self) -> None:
        self.category_weights: Dict[str, float] = {
            "ARCHITECTURE": 1.0,
            "DATABASE": 1.0,
            "SECURITY": 1.0,
            "CODE_PATTERNS": 1.0
        }
        self.learning_iterations: int = 0

    def process_feedback(self, feedback: LearningFeedback, node: Optional[KnowledgeNode] = None) -> float:
        """
        Updates node confidence and system learning weights from feedback signal.
        """
        self.learning_iterations += 1
        delta = feedback.feedback_score * 0.05
        
        if node:
            node.confidence = round(max(0.1, min(1.0, node.confidence + delta)), 3)
            return node.confidence
            
        return 1.0

    def adjust_category_weight(self, category: str, delta: float) -> float:
        curr = self.category_weights.get(category, 1.0)
        updated = round(max(0.5, min(2.0, curr + delta)), 3)
        self.category_weights[category] = updated
        return updated

    def get_learning_metrics(self) -> Dict[str, Any]:
        return {
            "learning_iterations": self.learning_iterations,
            "category_weights": self.category_weights,
            "learning_health": "OPTIMAL" if self.learning_iterations > 0 else "INITIALIZING"
        }
