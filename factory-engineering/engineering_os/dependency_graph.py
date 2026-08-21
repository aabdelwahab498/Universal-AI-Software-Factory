# factory-engineering/engineering_os/dependency_graph.py
"""Dependency Graph - DAG tracking entity dependencies and impact analysis."""

from __future__ import annotations
from typing import Dict, List, Set, Any, Optional
from dataclasses import dataclass, field


@dataclass
class DependencyNode:
    node_id: str
    node_type: str  # Project, Epic, Story, Task, Artifact, Deployment, Release, Feedback
    name: str
    dependencies: Set[str] = field(default_factory=set)
    dependents: Set[str] = field(default_factory=set)


class DependencyGraph:
    """DAG tracking project software hierarchy and impact analysis."""

    def __init__(self) -> None:
        self._nodes: Dict[str, DependencyNode] = {}

    def add_node(self, node_id: str, node_type: str, name: str) -> DependencyNode:
        if node_id not in self._nodes:
            self._nodes[node_id] = DependencyNode(node_id=node_id, node_type=node_type, name=name)
        return self._nodes[node_id]

    def add_dependency(self, parent_id: str, child_id: str) -> None:
        """parent_id depends on child_id (e.g., Epic depends on Story)."""
        if parent_id in self._nodes and child_id in self._nodes:
            self._nodes[parent_id].dependencies.add(child_id)
            self._nodes[child_id].dependents.add(parent_id)

    def get_node(self, node_id: str) -> Optional[DependencyNode]:
        return self._nodes.get(node_id)

    def analyze_impact(self, modified_node_id: str) -> Dict[str, Any]:
        """Performs BFS/DFS to identify all upstream entities impacted by a change."""
        if modified_node_id not in self._nodes:
            return {"impacted_nodes": [], "impact_count": 0}

        visited: Set[str] = set()
        queue = [modified_node_id]

        while queue:
            curr_id = queue.pop(0)
            if curr_id in visited:
                continue
            visited.add(curr_id)

            curr_node = self._nodes[curr_id]
            for dep_id in curr_node.dependents:
                if dep_id not in visited:
                    queue.append(dep_id)

        impacted = [self._nodes[nid].name for nid in visited if nid != modified_node_id]
        return {
            "root_change_id": modified_node_id,
            "impacted_nodes": list(visited - {modified_node_id}),
            "impacted_names": impacted,
            "impact_count": len(impacted)
        }

    def to_dict(self) -> Dict[str, Any]:
        return {
            "total_nodes": len(self._nodes),
            "nodes": {
                nid: {
                    "type": node.node_type,
                    "name": node.name,
                    "dependencies": list(node.dependencies),
                    "dependents": list(node.dependents)
                } for nid, node in self._nodes.items()
            }
        }
