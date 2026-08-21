# factory-runtime/intelligence/knowledge_graph.py
"""Project Knowledge Graph Foundation - Relational Graph linking Projects, Modules, Agents & Artifacts."""

from __future__ import annotations
import uuid
import time
from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass, field


@dataclass
class KnowledgeNode:
    node_id: str
    node_type: str  # PROJECT, MODULE, AGENT, ARTIFACT, DECISION, FAILURE, SOLUTION
    name: str
    attributes: Dict[str, Any] = field(default_factory=dict)


@dataclass
class KnowledgeEdge:
    source_id: str
    target_id: str
    relationship: str  # CONTAINS, GENERATED_BY, DEPENDS_ON, RESOLVED_BY, PRODUCES


class ProjectKnowledgeGraph:
    """Relational knowledge graph representing enterprise software topology and execution dependencies."""

    def __init__(self) -> None:
        self.nodes: Dict[str, KnowledgeNode] = {}
        self.edges: List[KnowledgeEdge] = []

    def add_node(self, node_id: str, node_type: str, name: str, attributes: Optional[Dict[str, Any]] = None) -> KnowledgeNode:
        node = KnowledgeNode(node_id=node_id, node_type=node_type.upper(), name=name, attributes=attributes or {})
        self.nodes[node_id] = node
        return node

    def add_edge(self, source_id: str, target_id: str, relationship: str) -> KnowledgeEdge:
        edge = KnowledgeEdge(source_id=source_id, target_id=target_id, relationship=relationship.upper())
        self.edges.append(edge)
        return edge

    def get_related_nodes(self, node_id: str, relationship: Optional[str] = None) -> List[KnowledgeNode]:
        targets: Set[str] = set()
        for e in self.edges:
            if e.source_id == node_id and (not relationship or e.relationship == relationship.upper()):
                targets.add(e.target_id)
            elif e.target_id == node_id and (not relationship or e.relationship == relationship.upper()):
                targets.add(e.source_id)

        return [self.nodes[tid] for tid in targets if tid in self.nodes]

    def build_project_topology(self, project_id: str, project_name: str) -> None:
        p_node = self.add_node(project_id, "PROJECT", project_name)
        mod_node = self.add_node(f"mod-{project_id}-core", "MODULE", f"{project_name} Core Module")
        agent_node = self.add_node("agent-architect", "AGENT", "ArchitectAgent")
        art_node = self.add_node(f"art-{project_id}-main", "ARTIFACT", "main.py")

        self.add_edge(project_id, mod_node.node_id, "CONTAINS")
        self.add_edge(mod_node.node_id, agent_node.node_id, "GENERATED_BY")
        self.add_edge(agent_node.node_id, art_node.node_id, "PRODUCES")

    def get_graph_summary(self) -> Dict[str, Any]:
        types = set(n.node_type for n in self.nodes.values())
        return {
            "total_nodes": len(self.nodes),
            "total_edges": len(self.edges),
            "node_types": list(types)
        }
