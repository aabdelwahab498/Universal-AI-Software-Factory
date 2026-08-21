# factory-engineering/engineering_os/knowledge_graph.py
"""Engineering Knowledge Graph - Typed nodes and relational edges for organizational intelligence."""

from __future__ import annotations
import uuid
import time
from typing import Dict, List, Set, Any, Optional
from dataclasses import dataclass, field


@dataclass
class KnowledgeNode:
    node_id: str
    node_type: str  # Projects, Architectures, Patterns, Technologies, Frameworks, Problems, Solutions, Incidents, Reviews, Developers, Customers, Domains
    title: str
    content: Dict[str, Any] = field(default_factory=dict)
    tags: List[str] = field(default_factory=list)
    created_at: float = field(default_factory=time.time)


@dataclass
class KnowledgeEdge:
    source_id: str
    target_id: str
    relation: str  # Uses, Depends On, Replaces, Improves, Derived From, Failed Because, Succeeded Because, Referenced By
    weight: float = 1.0


class KnowledgeGraph:
    """Organizational Knowledge Graph for cross-project intelligence."""

    def __init__(self) -> None:
        self._nodes: Dict[str, KnowledgeNode] = {}
        self._edges: List[KnowledgeEdge] = []

    def add_node(self, node_type: str, title: str, content: Dict[str, Any], tags: Optional[List[str]] = None) -> KnowledgeNode:
        node_id = f"kn-{uuid.uuid4().hex[:12]}"
        node = KnowledgeNode(
            node_id=node_id,
            node_type=node_type,
            title=title,
            content=content,
            tags=tags or []
        )
        self._nodes[node_id] = node
        return node

    def add_relation(self, source_id: str, target_id: str, relation: str, weight: float = 1.0) -> None:
        if source_id in self._nodes and target_id in self._nodes:
            self._edges.append(KnowledgeEdge(source_id=source_id, target_id=target_id, relation=relation, weight=weight))

    def search_knowledge(self, query: str, node_type: Optional[str] = None) -> List[KnowledgeNode]:
        q_lower = query.lower()
        results: List[KnowledgeNode] = []
        for node in self._nodes.values():
            if node_type and node.node_type.lower() != node_type.lower():
                continue
            if q_lower in node.title.lower() or any(q_lower in tag.lower() for tag in node.tags):
                results.append(node)
            elif any(q_lower in str(v).lower() for v in node.content.values()):
                results.append(node)
        return results

    def get_related(self, node_id: str, relation: Optional[str] = None) -> List[Dict[str, Any]]:
        related: List[Dict[str, Any]] = []
        for edge in self._edges:
            if edge.source_id == node_id:
                if not relation or edge.relation.lower() == relation.lower():
                    target_node = self._nodes.get(edge.target_id)
                    if target_node:
                        related.append({
                            "relation": edge.relation,
                            "node": target_node
                        })
            elif edge.target_id == node_id:
                if not relation or edge.relation.lower() == relation.lower():
                    source_node = self._nodes.get(edge.source_id)
                    if source_node:
                        related.append({
                            "relation": f"inverse_{edge.relation}",
                            "node": source_node
                        })
        return related

    def to_dict(self) -> Dict[str, Any]:
        return {
            "total_nodes": len(self._nodes),
            "total_edges": len(self._edges),
            "node_types": list(set(n.node_type for n in self._nodes.values()))
        }
