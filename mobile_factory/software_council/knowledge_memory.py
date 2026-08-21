"""
Engineering Knowledge Memory (v1.0.0)
Stores historical council decisions, successful architectures, failed approaches, and optimization lessons
with similarity search interface.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.software_council.models import EngineeringDecision


class EngineeringKnowledgeMemory:
    """
    Long-term memory store for software council engineering decisions and historical lessons.
    """

    def __init__(self) -> None:
        self.decisions_memory: List[EngineeringDecision] = []
        self.successful_architectures: List[Dict[str, Any]] = [
            {"domain_type": "CRUD", "architecture": "Clean Architecture", "rating": 5.0},
            {"domain_type": "ERP", "architecture": "DDD + CQRS + Clean Architecture", "rating": 5.0},
            {"domain_type": "AI_SAAS", "architecture": "Clean Architecture + Async Event Pipeline + RAG Gateway", "rating": 5.0}
        ]
        self.failed_approaches: List[Dict[str, Any]] = [
            {"domain_type": "ENTERPRISE", "approach": "Monolithic Spaghetti DB", "failure_reason": "Tight coupling & deadlock risk"},
            {"domain_type": "SECURITY_SENSITIVE", "approach": "Plain-text passwords", "failure_reason": "Security vulnerability"}
        ]
        self.optimization_lessons: List[str] = [
            "Always wrap external HTTP calls in Circuit Breaker policies",
            "Use Redis for session token caching to avoid DB bottleneck"
        ]

    def store_decision(self, decision: EngineeringDecision) -> None:
        """Stores a decision into memory."""
        self.decisions_memory.append(decision)

    def search_similar_decisions(self, topic_query: str) -> List[EngineeringDecision]:
        """
        Similarity search interface over historical decisions.

        Returns:
            List of matching EngineeringDecision objects.
        """
        query_lower = topic_query.lower()
        return [
            dec for dec in self.decisions_memory
            if query_lower in dec.topic.lower() or query_lower in dec.selected_solution.lower()
        ]

    def get_historical_recommendations(self, domain_type: str) -> List[str]:
        """Retrieves past successful recommendations for a given domain type."""
        d_type = domain_type.upper()
        recs = []
        for item in self.successful_architectures:
            if item["domain_type"] == d_type:
                recs.append(f"Recommended Architecture: {item['architecture']}")
        return recs or ["Recommended Architecture: Clean Architecture"]
