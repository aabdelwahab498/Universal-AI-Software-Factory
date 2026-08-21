# factory-runtime/intelligence/context_retrieval.py
"""Knowledge Context Engine - Pre-Execution Context Retrieval & Prompt Assembly."""

from __future__ import annotations
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from .persistent_memory import PersistentIntelligenceMemory, IntelligenceRecord


@dataclass
class AssembledPromptContext:
    agent_name: str
    original_prompt: str
    retrieved_decisions: List[Dict[str, Any]] = field(default_factory=list)
    retrieved_patterns: List[Dict[str, Any]] = field(default_factory=list)
    retrieved_failures: List[Dict[str, Any]] = field(default_factory=list)
    engineering_rules: List[str] = field(default_factory=list)
    assembled_prompt: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "agent_name": self.agent_name,
            "original_prompt": self.original_prompt,
            "retrieved_decisions_count": len(self.retrieved_decisions),
            "retrieved_patterns_count": len(self.retrieved_patterns),
            "retrieved_failures_count": len(self.retrieved_failures),
            "engineering_rules_count": len(self.engineering_rules),
            "assembled_prompt_length": len(self.assembled_prompt)
        }


class KnowledgeContextEngine:
    """Pre-execution context retrieval engine assembling organizational knowledge into prompts before agent invocation."""

    def __init__(self, memory: Optional[PersistentIntelligenceMemory] = None) -> None:
        self.memory = memory or PersistentIntelligenceMemory()

    def assemble_context(self, agent_name: str, raw_prompt: str, project_id: str = "global") -> AssembledPromptContext:
        decisions_records = self.memory.query_memory(raw_prompt, category="DECISION", project_id=project_id, limit=3)
        patterns_records = self.memory.query_memory(raw_prompt, category="PATTERN", project_id=project_id, limit=3)
        failures_records = self.memory.query_memory(raw_prompt, category="FAILURE", project_id=project_id, limit=2)
        rules_records = self.memory.query_memory("architecture", category="KNOWLEDGE", project_id="global", limit=2)

        decisions = [{"concept": r.key_concept, "content": r.content} for r in decisions_records]
        patterns = [{"concept": r.key_concept, "content": r.content} for r in patterns_records]
        failures = [{"concept": r.key_concept, "content": r.content} for r in failures_records]
        rules = [r.content.get("description", r.key_concept) for r in rules_records]

        prompt_sections = [
            f"=== AGENT ROLE & PROMPT ({agent_name}) ===",
            raw_prompt
        ]

        if decisions:
            prompt_sections.append("\n=== RELEVANT ARCHITECTURAL DECISIONS (ADRs) ===")
            for d in decisions:
                prompt_sections.append(f"- {d['concept']}: {d['content']}")

        if patterns:
            prompt_sections.append("\n=== REUSABLE PATTERNS & BEST PRACTICES ===")
            for p in patterns:
                prompt_sections.append(f"- {p['concept']}: {p['content']}")

        if failures:
            prompt_sections.append("\n=== PREVIOUS EXECUTION FAILURES TO AVOID ===")
            for f in failures:
                prompt_sections.append(f"- WARNING ({f['concept']}): {f['content']}")

        if rules:
            prompt_sections.append("\n=== MANDATORY ENGINEERING RULES ===")
            for r in rules:
                prompt_sections.append(f"- {r}")

        assembled_text = "\n".join(prompt_sections)

        return AssembledPromptContext(
            agent_name=agent_name,
            original_prompt=raw_prompt,
            retrieved_decisions=decisions,
            retrieved_patterns=patterns,
            retrieved_failures=failures,
            engineering_rules=rules,
            assembled_prompt=assembled_text
        )
