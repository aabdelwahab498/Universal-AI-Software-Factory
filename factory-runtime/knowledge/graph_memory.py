from dataclasses import dataclass, field
from typing import Dict, Any, List, Set, Optional

@dataclass
class GraphNode:
    id: str
    node_type: str  # class, service, repository, frontend, backend, database, artifact
    label: str
    properties: Dict[str, Any] = field(default_factory=dict)

@dataclass
class GraphEdge:
    source_id: str
    target_id: str
    relation_type: str  # depends_on, calls, generated, inherits_from, queries
    properties: Dict[str, Any] = field(default_factory=dict)

class GraphMemory:
    """
    Graph Memory Engine supporting graph traversal, dependency search, and impact analysis.
    """
    def __init__(self):
        self._nodes: Dict[str, GraphNode] = {}
        self._outgoing: Dict[str, List[GraphEdge]] = {}
        self._incoming: Dict[str, List[GraphEdge]] = {}

    def add_node(self, node: GraphNode) -> None:
        self._nodes[node.id] = node
        if node.id not in self._outgoing:
            self._outgoing[node.id] = []
        if node.id not in self._incoming:
            self._incoming[node.id] = []

    def add_edge(self, edge: GraphEdge) -> None:
        if edge.source_id not in self._nodes:
            self.add_node(GraphNode(id=edge.source_id, node_type="generic", label=edge.source_id))
        if edge.target_id not in self._nodes:
            self.add_node(GraphNode(id=edge.target_id, node_type="generic", label=edge.target_id))

        self._outgoing[edge.source_id].append(edge)
        self._incoming[edge.target_id].append(edge)

    def get_node(self, node_id: str) -> Optional[GraphNode]:
        return self._nodes.get(node_id)

    def get_dependencies(self, node_id: str, relation_type: Optional[str] = None) -> List[GraphNode]:
        edges = self._outgoing.get(node_id, [])
        result = []
        for e in edges:
            if relation_type and e.relation_type != relation_type:
                continue
            if e.target_id in self._nodes:
                result.append(self._nodes[e.target_id])
        return result

    def get_dependents(self, node_id: str, relation_type: Optional[str] = None) -> List[GraphNode]:
        edges = self._incoming.get(node_id, [])
        result = []
        for e in edges:
            if relation_type and e.relation_type != relation_type:
                continue
            if e.source_id in self._nodes:
                result.append(self._nodes[e.source_id])
        return result

    def traverse(self, start_id: str, max_depth: int = 3) -> List[GraphNode]:
        visited = set()
        queue = [(start_id, 0)]
        result = []

        while queue:
            curr_id, depth = queue.pop(0)
            if curr_id in visited or depth > max_depth:
                continue
            visited.add(curr_id)
            if curr_id in self._nodes:
                result.append(self._nodes[curr_id])

            for edge in self._outgoing.get(curr_id, []) + self._incoming.get(curr_id, []):
                next_id = edge.target_id if edge.source_id == curr_id else edge.source_id
                if next_id not in visited:
                    queue.append((next_id, depth + 1))

        return result

    def impact_analysis(self, target_node_id: str) -> Dict[str, Any]:
        """
        Determines affected upstream and downstream components if target_node_id is modified.
        """
        affected_downstream = self.get_dependents(target_node_id)
        affected_upstream = self.get_dependencies(target_node_id)

        return {
            "target": target_node_id,
            "direct_dependents_count": len(affected_downstream),
            "direct_dependents": [n.id for n in affected_downstream],
            "direct_dependencies_count": len(affected_upstream),
            "direct_dependencies": [n.id for n in affected_upstream],
            "transitive_impact_nodes": [n.id for n in self.traverse(target_node_id, max_depth=2)]
        }
