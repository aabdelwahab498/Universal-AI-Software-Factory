"""
Relationship Builder (v1.0.0)
Discovers and constructs typed edges between KnowledgeNodes:
USES, DEPENDS_ON, GENERATES, IMPLEMENTS, VIOLATES, FIXES, REQUIRES, OPTIMIZES,
DEPLOYS_TO, COMMUNICATES_WITH, OWNS, INHERITS, CALLS, RELATES_TO.
"""

from __future__ import annotations
import uuid
from typing import List, Dict, Any
from mobile_factory.knowledge_engine.models import KnowledgeNode, KnowledgeEdge, RelationType, NodeType


class RelationshipBuilder:
    """
    Creates relationship edges connecting KnowledgeNodes based on semantic heuristics.
    """

    def create_edge(
        self,
        source: KnowledgeNode,
        target: KnowledgeNode,
        relation_type: RelationType,
        weight: float = 1.0,
        properties: Optional[Dict[str, Any]] = None
    ) -> KnowledgeEdge:
        edge_id = f"edge_{relation_type.value.lower()}_{uuid.uuid4().hex[:8]}"
        return KnowledgeEdge(
            edge_id=edge_id,
            source_id=source.node_id,
            target_id=target.node_id,
            relation_type=relation_type,
            weight=weight,
            properties=properties or {}
        )

    def infer_project_relationships(self, nodes: List[KnowledgeNode]) -> List[KnowledgeEdge]:
        """
        Infers logical architecture and dependency edges among extracted nodes.
        """
        edges: List[KnowledgeEdge] = []
        node_map = {n.node_type: n for n in nodes}
        
        proj_node = node_map.get(NodeType.PROJECT)
        arch_node = node_map.get(NodeType.ARCHITECTURE)
        svc_node = node_map.get(NodeType.SERVICE)
        db_node = node_map.get(NodeType.DATABASE)
        redis_node = node_map.get(NodeType.REDIS)
        k8s_node = node_map.get(NodeType.KUBERNETES)
        gov_node = node_map.get(NodeType.GOVERNANCE_RULE)

        if proj_node and arch_node:
            edges.append(self.create_edge(proj_node, arch_node, RelationType.USES))
        if proj_node and svc_node:
            edges.append(self.create_edge(proj_node, svc_node, RelationType.OWNS))
        if svc_node and db_node:
            edges.append(self.create_edge(svc_node, db_node, RelationType.COMMUNICATES_WITH))
        if svc_node and redis_node:
            edges.append(self.create_edge(svc_node, redis_node, RelationType.USES))
        if svc_node and k8s_node:
            edges.append(self.create_edge(svc_node, k8s_node, RelationType.DEPLOYS_TO))
        if proj_node and gov_node:
            edges.append(self.create_edge(proj_node, gov_node, RelationType.REQUIRES))

        return edges
