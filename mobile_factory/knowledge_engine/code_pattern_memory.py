"""
Code Pattern Memory (v1.0.0)
Indexes reusable software engineering design patterns:
Repository, DI, Validation, Authentication, Authorization, Logging, Caching, Retry, Circuit Breaker, Rate Limiting.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.knowledge_engine.models import PatternKnowledge


class CodePatternMemory:
    """
    Stores reusable design patterns and snippet implementations.
    """

    def __init__(self) -> None:
        self.patterns: Dict[str, PatternKnowledge] = {}
        self._seed_patterns()

    def _seed_patterns(self) -> None:
        defaults = [
            PatternKnowledge("pat_repo", "Repository Pattern", "DATA_ACCESS", "class BaseRepository: pass", 12, 0.98),
            PatternKnowledge("pat_di", "Dependency Injection", "ARCHITECTURE", "def inject(): pass", 15, 0.99),
            PatternKnowledge("pat_cb", "Circuit Breaker", "RESILIENCE", "class CircuitBreaker: pass", 8, 0.95),
            PatternKnowledge("pat_retry", "Exponential Retry", "RESILIENCE", "def retry_with_backoff(): pass", 10, 0.96)
        ]
        for d in defaults:
            self.store_pattern(d)

    def store_pattern(self, pattern: PatternKnowledge) -> None:
        self.patterns[pattern.pattern_id] = pattern

    def find_patterns_by_category(self, category: str) -> List[PatternKnowledge]:
        return [p for p in self.patterns.values() if p.category.lower() == category.lower()]

    def list_all_patterns(self) -> List[PatternKnowledge]:
        return list(self.patterns.values())
