"""
Entity Extractor (v1.0.0)
Extracts KnowledgeNodes from various factory reports and artifacts across:
Architecture, Code Generation, Verification, Governance, Business Intelligence,
Digital Twin Simulation, Software Council, Product Intelligence, and Delivery reports.
"""

from __future__ import annotations
from typing import Dict, Any, List
from mobile_factory.knowledge_engine.models import KnowledgeNode, NodeType
from mobile_factory.knowledge_engine.ontology_builder import OntologyBuilder


class EntityExtractor:
    """
    Parses factory reports and extracts ontology entities.
    """

    def __init__(self, ontology_builder: Optional[OntologyBuilder] = None) -> None:
        self.ontology_builder = ontology_builder or OntologyBuilder()

    def extract_from_project_run(
        self,
        project_name: str,
        idea_prompt: str,
        upstream_data: Dict[str, Any]
    ) -> List[KnowledgeNode]:
        """
        Extracts a full suite of ontology nodes from factory execution results.
        """
        nodes: List[KnowledgeNode] = []

        # 1. Project Entity
        proj_node = self.ontology_builder.create_project_node(project_name)
        nodes.append(proj_node)

        # 2. Product Intelligence Entities
        feat_node = self.ontology_builder.create_node(
            NodeType.FEATURE, f"{project_name} Core Features", {"idea_prompt": idea_prompt}
        )
        nodes.append(feat_node)

        # 3. Architecture Entities
        arch_type = upstream_data.get("architecture_type", "MICROSERVICES")
        arch_node = self.ontology_builder.create_architecture_node(arch_type)
        nodes.append(arch_node)

        # Services & DataStores
        svc_node = self.ontology_builder.create_service_node(f"{project_name}_API_Service")
        db_node = self.ontology_builder.create_database_node(f"{project_name}_DB", "PostgreSQL")
        redis_node = self.ontology_builder.create_node(NodeType.REDIS, f"{project_name}_Cache")
        kafka_node = self.ontology_builder.create_node(NodeType.KAFKA, f"{project_name}_Broker")
        k8s_node = self.ontology_builder.create_node(NodeType.KUBERNETES, f"{project_name}_Cluster")
        
        nodes.extend([svc_node, db_node, redis_node, kafka_node, k8s_node])

        # 4. Governance & Business Entities
        gov_node = self.ontology_builder.create_node(
            NodeType.GOVERNANCE_RULE,
            upstream_data.get("compliance_standard", "GDPR")
        )
        biz_node = self.ontology_builder.create_node(
            NodeType.ROI,
            f"{project_name}_Financial_Model",
            {"mrr": upstream_data.get("mrr", 50000.0)}
        )
        nodes.extend([gov_node, biz_node])

        return nodes
