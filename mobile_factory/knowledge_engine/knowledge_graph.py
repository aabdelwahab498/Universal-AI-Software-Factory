"""
Knowledge Graph Engine (v1.0.0)
Implements graph operations: node/edge indexing, BFS/DFS graph traversal,
shortest path discovery, impact analysis, dependency graph extraction, and incremental updates.
"""

from __future__ import annotations
from collections import deque
from typing import Dict, Any, List, Optional, Set, Tuple
from mobile_factory.knowledge_engine.models import KnowledgeGraph, KnowledgeNode, KnowledgeEdge, RelationType, NodeType


class KnowledgeGraphManager:
    """
    Manages and queries the KnowledgeGraph structure.
    """

    def __init__(self, graph: Optional[KnowledgeGraph] = None) -> None:
        self.graph = graph or KnowledgeGraph()

    def add_nodes_and_edges(
        self,
        nodes: List[KnowledgeNode],
        edges: List[KnowledgeEdge]
    ) -> None:
        """
        Incrementally adds nodes and edges to the Knowledge Graph.
        """
        for n in nodes:
            self.graph.add_node(n)
        for e in edges:
            self.graph.add_edge(e)

    def find_shortest_path(self, start_node_id: str, target_node_id: str) -> List[str]:
        """
        Finds the shortest path between two nodes using Breadth-First Search (BFS).
        """
        if start_node_id not in self.graph.nodes or target_node_id not in self.graph.nodes:
            return []
            
        if start_node_id == target_node_id:
            return [start_node_id]

        visited: Set[str] = {start_node_id}
        queue: deque[Tuple[str, List[str]]] = deque([(start_node_id, [start_node_id])])

        while queue:
            current, path = queue.popleft()
            edge_ids = self.graph.adjacency.get(current, [])
            
            for edge_id in edge_ids:
                edge = self.graph.edges.get(edge_id)
                if not edge:
                    continue
                neighbor = edge.target_id
                
                if neighbor == target_node_id:
                    return path + [neighbor]
                
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))

        return []

    def get_impact_nodes(self, node_id: str, max_depth: int = 3) -> List[KnowledgeNode]:
        """
        Performs graph traversal to identify all downstream nodes impacted by changes to target node.
        """
        if node_id not in self.graph.nodes:
            return []

        impacted: List[KnowledgeNode] = []
        visited: Set[str] = {node_id}
        queue: deque[Tuple[str, int]] = deque([(node_id, 0)])

        while queue:
            curr_id, depth = queue.popleft()
            if depth >= max_depth:
                continue

            for edge_id in self.graph.adjacency.get(curr_id, []):
                edge = self.graph.edges.get(edge_id)
                if not edge:
                    continue
                target_id = edge.target_id
                if target_id not in visited:
                    visited.add(target_id)
                    target_node = self.graph.nodes.get(target_id)
                    if target_node:
                        impacted.append(target_node)
                    queue.append((target_id, depth + 1))

        return impacted

    def get_dependency_subgraph(self, node_id: str) -> Dict[str, Any]:
        """
        Extracts dependency subgraph for a given node.
        """
        deps = self.get_impact_nodes(node_id, max_depth=2)
        return {
            "root_node_id": node_id,
            "dependency_count": len(deps),
            "dependencies": [d.name for d in deps]
        }
