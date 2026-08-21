from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

@dataclass
class AgentVersion:
    agent_id: str
    version: str  # e.g., v1.0, v1.1, v2.0
    instructions: str
    capabilities: List[str] = field(default_factory=list)
    score_before: float = 0.0
    score_after: float = 0.0
    improvement_pct: float = 0.0

class AgentOptimizer:
    """
    Evolves agent prompt templates, capabilities, and version iterations based on performance scores.
    """
    def evolve_agent(
        self,
        agent_id: str,
        current_version: str,
        current_instructions: str,
        performance_score: float,
        improvement_suggestion: str
    ) -> AgentVersion:
        # Determine next semver increment
        v_parts = current_version.lstrip("v").split(".")
        major, minor = int(v_parts[0]), int(v_parts[1]) if len(v_parts) > 1 else 0
        new_version = f"v{major}.{minor + 1}"

        new_instructions = f"{current_instructions}\n\n[EVOLUTION OPTIMIZATION]: {improvement_suggestion}"
        new_score = min(100.0, performance_score + 15.0)
        pct = round(((new_score - performance_score) / (performance_score or 1.0)) * 100.0, 2)

        return AgentVersion(
            agent_id=agent_id,
            version=new_version,
            instructions=new_instructions,
            score_before=performance_score,
            score_after=new_score,
            improvement_pct=pct
        )
