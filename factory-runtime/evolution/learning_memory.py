from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from knowledge.knowledge_engine import KnowledgeEngine

@dataclass
class LearningPattern:
    pattern_id: str
    category: str  # successful_pattern, failed_approach, optimization
    description: str
    metadata: Dict[str, Any] = field(default_factory=dict)

class LearningMemory:
    """
    Stores successful execution patterns, failed approaches, and optimization logs in Knowledge Engine v0.8.
    """
    def __init__(self, knowledge_engine: Optional[KnowledgeEngine] = None):
        self.knowledge_engine = knowledge_engine or KnowledgeEngine()
        self._patterns: List[LearningPattern] = []

    def record_pattern(self, pattern_id: str, category: str, description: str) -> LearningPattern:
        lp = LearningPattern(pattern_id=pattern_id, category=category, description=description)
        self._patterns.append(lp)
        return lp

    def list_patterns(self, category: Optional[str] = None) -> List[LearningPattern]:
        if category:
            return [p for p in self._patterns if p.category == category]
        return list(self._patterns)
