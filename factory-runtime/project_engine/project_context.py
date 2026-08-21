import time
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from knowledge.knowledge_engine import KnowledgeEngine

@dataclass
class DecisionEntry:
    entry_id: str
    phase: str
    topic: str
    decision: str
    timestamp: float = field(default_factory=time.time)

class ProjectContextEngine:
    """
    Maintains active project context, requirements, decisions, specs, and indexes them into the Knowledge Engine.
    """
    def __init__(self, knowledge_engine: Optional[KnowledgeEngine] = None):
        self.knowledge_engine = knowledge_engine or KnowledgeEngine()
        self._requirements: Dict[str, Any] = {}
        self._architecture: Dict[str, Any] = {}
        self._tech_stack: Dict[str, Any] = {}
        self._specs: Dict[str, Any] = {}
        self._decisions: List[DecisionEntry] = []

    def set_requirements(self, reqs: Dict[str, Any]) -> None:
        self._requirements = reqs

    def set_architecture(self, arch: Dict[str, Any]) -> None:
        self._architecture = arch

    def set_tech_stack(self, stack: Dict[str, Any]) -> None:
        self._tech_stack = stack

    def add_specification(self, spec_type: str, content: Dict[str, Any]) -> None:
        self._specs[spec_type] = content

    def record_decision(self, entry_id: str, phase: str, topic: str, decision: str) -> DecisionEntry:
        de = DecisionEntry(entry_id=entry_id, phase=phase, topic=topic, decision=decision)
        self._decisions.append(de)
        return de

    def get_full_context(self) -> Dict[str, Any]:
        return {
            "requirements": self._requirements,
            "architecture": self._architecture,
            "tech_stack": self._tech_stack,
            "specifications": self._specs,
            "decisions": [de.__dict__ for de in self._decisions]
        }
