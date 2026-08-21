# factory-engineering/engineering_os/capability_graph.py
"""Capability Graph - Graph structure for agent skills, capabilities, and optimal agent matching."""

from __future__ import annotations
from typing import Dict, List, Set, Any, Optional
from dataclasses import dataclass, field


@dataclass
class CapabilityNode:
    name: str
    category: str
    weight: float = 1.0
    connections: Set[str] = field(default_factory=set)


class CapabilityGraph:
    """Graph representation of engineering skills and capabilities."""

    def __init__(self) -> None:
        self._nodes: Dict[str, CapabilityNode] = {}
        self._agent_skills: Dict[str, Set[str]] = {}
        self._initialize_default_graph()

    def _initialize_default_graph(self) -> None:
        default_chains = [
            ["backend-engineer", "rest-api", "authentication", "jwt", "oauth", "security", "performance", "caching", "scalability"],
            ["frontend-engineer", "ui-design", "react", "state-management", "responsive-layout", "performance"],
            ["database-engineer", "sql-design", "schema-migration", "indexing", "query-optimization", "performance"],
            ["ai-engineer", "llm-prompting", "embeddings", "vector-db", "rag-pipeline", "fine-tuning"],
            ["qa-engineer", "unit-testing", "integration-testing", "e2e-testing", "test-automation"],
            ["security-engineer", "vulnerability-scan", "access-control", "encryption", "compliance"],
            ["devops-engineer", "ci-cd-pipeline", "docker-containerization", "kubernetes", "cloud-deployment"]
        ]
        for chain in default_chains:
            for i in range(len(chain) - 1):
                self.add_edge(chain[i], chain[i + 1])

    def add_node(self, name: str, category: str = "general", weight: float = 1.0) -> CapabilityNode:
        key = name.lower()
        if key not in self._nodes:
            self._nodes[key] = CapabilityNode(name=key, category=category, weight=weight)
        return self._nodes[key]

    def add_edge(self, source: str, target: str) -> None:
        node_a = self.add_node(source)
        node_b = self.add_node(target)
        node_a.connections.add(node_b.name)
        node_b.connections.add(node_a.name)

    def register_agent_skills(self, agent_id: str, skills: List[str]) -> None:
        self._agent_skills[agent_id] = {s.lower() for s in skills}
        for s in skills:
            self.add_node(s.lower())

    def find_matching_agents(self, required_capabilities: List[str]) -> List[Dict[str, Any]]:
        req_set = {r.lower() for r in required_capabilities}
        scores: List[Dict[str, Any]] = []

        for agent_id, skills in self._agent_skills.items():
            exact_matches = req_set.intersection(skills)
            # Traverse graph for 1-hop implied capabilities
            implied: Set[str] = set()
            for skill in skills:
                if skill in self._nodes:
                    implied.update(self._nodes[skill].connections)

            implied_matches = req_set.intersection(implied) - exact_matches
            match_score = (len(exact_matches) * 1.0) + (len(implied_matches) * 0.5)

            if match_score > 0:
                scores.append({
                    "agent_id": agent_id,
                    "score": round(match_score, 2),
                    "exact_matches": list(exact_matches),
                    "implied_matches": list(implied_matches)
                })

        scores.sort(key=lambda x: x["score"], reverse=True)
        return scores
