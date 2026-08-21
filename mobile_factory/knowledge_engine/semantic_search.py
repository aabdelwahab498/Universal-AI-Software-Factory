"""
Semantic Search (v1.0.0)
Executes vector similarity queries against the Knowledge Graph to find similar:
architectures, bugs, deployments, marketplace projects, ERPs, and AI SaaS applications.
"""

from __future__ import annotations
from typing import List, Dict, Any, Optional
from mobile_factory.knowledge_engine.models import KnowledgeGraph, KnowledgeNode, KnowledgeSearchResult, NodeType
from mobile_factory.knowledge_engine.embedding_engine import EmbeddingEngine


class SemanticSearch:
    """
    Executes semantic similarity search over indexed KnowledgeGraph nodes.
    """

    def __init__(
        self,
        graph: Optional[KnowledgeGraph] = None,
        embedding_engine: Optional[EmbeddingEngine] = None
    ) -> None:
        self.graph = graph or KnowledgeGraph()
        self.embedding_engine = embedding_engine or EmbeddingEngine()

    def search_similar_nodes(
        self,
        query: str,
        target_node_type: Optional[NodeType] = None,
        top_k: int = 5
    ) -> KnowledgeSearchResult:
        """
        Queries the Knowledge Graph using vector embeddings to find top_k most similar nodes.
        """
        query_vec = self.embedding_engine.generate_embedding(query)
        scored_nodes = []

        for node in self.graph.nodes.values():
            if target_node_type and node.node_type != target_node_type:
                continue
                
            # If node lacks embedding, generate dynamically
            if not node.embedding:
                node.embedding = self.embedding_engine.generate_embedding(f"{node.name} {node.node_type.value}")
                
            sim = self.embedding_engine.calculate_cosine_similarity(query_vec, node.embedding)
            scored_nodes.append((node, sim))

        # Sort by similarity descending
        scored_nodes.sort(key=lambda x: x[1], reverse=True)
        top_matches = scored_nodes[:top_k]

        matched_nodes = [m[0] for m in top_matches]
        scores = [m[1] for m in top_matches]

        return KnowledgeSearchResult(
            query=query,
            matched_nodes=matched_nodes,
            similarity_scores=scores,
            relevance_summary=f"Found {len(matched_nodes)} relevant knowledge nodes for query '{query}'."
        )

    def find_similar_architecture(self, idea_prompt: str) -> KnowledgeSearchResult:
        return self.search_similar_nodes(idea_prompt, target_node_type=NodeType.ARCHITECTURE)

    def find_similar_bug(self, error_description: str) -> KnowledgeSearchResult:
        return self.search_similar_nodes(error_description, target_node_type=NodeType.BUG)

    def find_similar_project(self, project_prompt: str) -> KnowledgeSearchResult:
        return self.search_similar_nodes(project_prompt, target_node_type=NodeType.PROJECT)
