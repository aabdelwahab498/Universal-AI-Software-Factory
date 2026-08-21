"""
Decision Memory (v1.0.0)
Stores architectural and engineering decisions along with rationale, trade-offs,
confidence scores, outcomes, and future usefulness ratings.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.knowledge_engine.models import DecisionKnowledge


class DecisionMemory:
    """
    Stores historical decisions to guide future engineering choices.
    """

    def __init__(self) -> None:
        self.decisions: Dict[str, DecisionKnowledge] = {}

    def store_decision(self, decision: DecisionKnowledge) -> None:
        self.decisions[decision.decision_id] = decision

    def find_decisions_by_topic(self, topic: str) -> List[DecisionKnowledge]:
        return [d for d in self.decisions.values() if topic.lower() in d.topic.lower()]

    def list_top_decisions(self, threshold: float = 0.85) -> List[DecisionKnowledge]:
        return [d for d in self.decisions.values() if d.outcome_rating >= threshold]
