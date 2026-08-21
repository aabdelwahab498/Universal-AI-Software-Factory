"""
Ontology Builder (v1.0.0)
Implements the Enterprise Engineering Ontology defining node types, metadata schemas,
and ontology validation rules for the Knowledge Graph.
"""

from __future__ import annotations
import uuid
from typing import Dict, Any, List, Optional
from mobile_factory.knowledge_engine.models import KnowledgeNode, NodeType


class OntologyBuilder:
    """
    Constructs strongly-typed KnowledgeNodes matching the Enterprise Engineering Ontology.
    """

    def create_node(
        self,
        node_type: NodeType,
        name: str,
        properties: Optional[Dict[str, Any]] = None,
        confidence: float = 1.0
    ) -> KnowledgeNode:
        """
        Creates a validated KnowledgeNode for a given ontology entity type.
        """
        node_id = f"node_{node_type.value.lower()}_{uuid.uuid4().hex[:8]}"
        props = properties or {}
        props["ontology_type"] = node_type.value
        
        return KnowledgeNode(
            node_id=node_id,
            node_type=node_type,
            name=name,
            properties=props,
            confidence=confidence
        )

    def create_project_node(self, project_name: str, domain: str = "Enterprise") -> KnowledgeNode:
        return self.create_node(NodeType.PROJECT, project_name, {"domain": domain})

    def create_architecture_node(self, arch_type: str) -> KnowledgeNode:
        return self.create_node(NodeType.ARCHITECTURE, arch_type, {"style": arch_type})

    def create_service_node(self, service_name: str, framework: str = "FastAPI") -> KnowledgeNode:
        return self.create_node(NodeType.SERVICE, service_name, {"framework": framework})

    def create_database_node(self, db_name: str, engine: str = "PostgreSQL") -> KnowledgeNode:
        return self.create_node(NodeType.DATABASE, db_name, {"engine": engine})

    def create_bug_node(self, bug_title: str, severity: str = "HIGH") -> KnowledgeNode:
        return self.create_node(NodeType.BUG, bug_title, {"severity": severity})

    def create_repair_node(self, repair_desc: str, strategy: str = "AUTOMATED") -> KnowledgeNode:
        return self.create_node(NodeType.REPAIR, repair_desc, {"strategy": strategy})
