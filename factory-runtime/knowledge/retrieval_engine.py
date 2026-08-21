from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional, Callable
from .vector_store import BaseVectorStore, VectorSearchResult
from .graph_memory import GraphMemory
from .embedding_manager import EmbeddingManager

@dataclass
class KnowledgeItem:
    item_id: str
    file_path: str
    symbol_name: Optional[str]
    content: str
    score: float
    metadata: Dict[str, Any] = field(default_factory=dict)
    graph_context: List[str] = field(default_factory=list)

class RetrievalEngine:
    """
    Multi-stage Knowledge Retrieval Engine supporting semantic vector search, hybrid keyword BM25-style matching,
    metadata filtering, graph expansion, and reranking hooks.
    """
    def __init__(
        self,
        vector_store: BaseVectorStore,
        embedding_manager: EmbeddingManager,
        graph_memory: Optional[GraphMemory] = None
    ):
        self.vector_store = vector_store
        self.embedding_manager = embedding_manager
        self.graph_memory = graph_memory or GraphMemory()
        self._rerankers: List[Callable[[List[KnowledgeItem]], List[KnowledgeItem]]] = []

    def register_reranker(self, reranker_func: Callable[[List[KnowledgeItem]], List[KnowledgeItem]]) -> None:
        self._rerankers.append(reranker_func)

    async def search(
        self,
        query: str,
        top_k: int = 5,
        metadata_filter: Optional[Dict[str, Any]] = None,
        hybrid_weight: float = 0.5,
        expand_graph: bool = True
    ) -> List[KnowledgeItem]:
        """
        Executes hybrid semantic vector search + keyword matching with graph expansion.
        """
        query_vec = await self.embedding_manager.generate_embedding(query)
        vector_results = await self.vector_store.search(query_vec, top_k=top_k * 2, metadata_filter=metadata_filter)

        items: List[KnowledgeItem] = []
        q_terms = set(query.lower().split())

        for res in vector_results:
            payload = res.record.payload
            content = payload.get("content", "")
            c_terms = set(content.lower().split())

            # Keyword overlap score
            keyword_score = len(q_terms.intersection(c_terms)) / (len(q_terms) or 1)
            hybrid_score = (res.score * (1.0 - hybrid_weight)) + (keyword_score * hybrid_weight)

            graph_ctx = []
            if expand_graph and res.record.payload.get("symbol_name"):
                sym = res.record.payload["symbol_name"]
                deps = self.graph_memory.get_dependencies(sym)
                graph_ctx = [d.id for d in deps]

            items.append(KnowledgeItem(
                item_id=res.record.id,
                file_path=payload.get("file_path", ""),
                symbol_name=payload.get("symbol_name"),
                content=content,
                score=hybrid_score,
                metadata=res.record.metadata,
                graph_context=graph_ctx
            ))

        # Apply reranking hooks if present
        for r_func in self._rerankers:
            items = r_func(items)

        items.sort(key=lambda x: x.score, reverse=True)
        return items[:top_k]
