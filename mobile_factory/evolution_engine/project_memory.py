"""
Project Experience Memory (v1.0.0)
Stores completed project records, architecture decisions, technology choices, code patterns,
verification/governance results, and business outcomes. Supports experience matching and similarity search.
"""

from __future__ import annotations
import uuid
from typing import Dict, Any, List, Optional
from mobile_factory.evolution_engine.models import ProjectExperience


class ProjectExperienceMemory:
    """
    Long-term project experience & historical memory store.
    """

    def __init__(self) -> None:
        self._memory: Dict[str, ProjectExperience] = {}

    def store_experience(self, exp: ProjectExperience) -> None:
        """Stores project experience in long-term memory."""
        self._memory[exp.project_id] = exp

    def get_experience(self, project_id: str) -> Optional[ProjectExperience]:
        """Retrieves project experience by ID."""
        return self._memory.get(project_id)

    def find_similar_experiences(self, domain_keyword: str) -> List[ProjectExperience]:
        """
        Finds historical project experiences matching domain keyword or prompt.

        Returns:
            List of matching ProjectExperience objects.
        """
        kw = domain_keyword.lower()
        matches = []
        for exp in self._memory.values():
            if kw in exp.project_name.lower() or kw in exp.idea_prompt.lower() or kw in exp.architecture_type.lower():
                matches.append(exp)

        # Fallback if no exact keyword match
        if not matches and self._memory:
            matches = list(self._memory.values())[:3]

        return matches

    def get_all_experiences(self) -> List[ProjectExperience]:
        """Returns all stored project experiences."""
        return list(self._memory.values())
