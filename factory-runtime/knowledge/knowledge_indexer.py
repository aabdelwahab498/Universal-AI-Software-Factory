import time
from pathlib import Path
from typing import Dict, Any, List, Optional

from .document_parser import DocumentParser
from .code_parser import CodeParser
from .semantic_chunker import SemanticChunker, KnowledgeChunk
from .embedding_manager import EmbeddingManager
from .vector_store import BaseVectorStore, VectorRecord
from .graph_memory import GraphMemory, GraphNode, GraphEdge
from .metadata_registry import MetadataRegistry, FileMetadata

class KnowledgeIndexer:
    """
    High-level Indexer orchestrating parsers, semantic chunker, embedding generation, vector store indexing,
    and graph memory relationship registration.
    """
    def __init__(
        self,
        vector_store: BaseVectorStore,
        embedding_manager: EmbeddingManager,
        graph_memory: GraphMemory,
        metadata_registry: MetadataRegistry
    ):
        self.vector_store = vector_store
        self.embedding_manager = embedding_manager
        self.graph_memory = graph_memory
        self.metadata_registry = metadata_registry

        self.doc_parser = DocumentParser()
        self.code_parser = CodeParser()
        self.chunker = SemanticChunker()

    async def index_file(self, file_path: Path) -> List[KnowledgeChunk]:
        if not file_path.exists():
            return []

        raw_content = file_path.read_text(encoding="utf-8", errors="ignore")
        ext = file_path.suffix.lower()

        chunks: List[KnowledgeChunk] = []

        if ext in [".py", ".ts", ".js", ".cs", ".java", ".sql"]:
            parsed_code = self.code_parser.parse_code(file_path)
            chunks = self.chunker.chunk_code(parsed_code, raw_content)

            # Register symbols in MetadataRegistry & GraphMemory
            for sym in parsed_code.symbols:
                self.metadata_registry.register_symbol(sym.name, str(file_path))
                node = GraphNode(id=sym.name, node_type=sym.symbol_type, label=sym.name, properties={"file": str(file_path)})
                self.graph_memory.add_node(node)

            for rel in parsed_code.relationships:
                edge = GraphEdge(source_id=rel["source"], target_id=rel["target"], relation_type=rel["type"])
                self.graph_memory.add_edge(edge)
        else:
            doc_node = self.doc_parser.parse_file(file_path)
            chunks = self.chunker.chunk_document(doc_node)

        # Batch embed and insert into VectorStore
        if chunks:
            texts = [c.content for c in chunks]
            vectors = await self.embedding_manager.batch_embeddings(texts)

            records = []
            for c, vec in zip(chunks, vectors):
                records.append(VectorRecord(
                    id=c.chunk_id,
                    vector=vec,
                    payload={
                        "file_path": c.file_path,
                        "symbol_name": c.symbol_name,
                        "content": c.content,
                        "chunk_type": c.chunk_type
                    },
                    metadata=c.metadata
                ))
            await self.vector_store.batch_insert(records)

        # Register metadata
        self.metadata_registry.register_file(FileMetadata(
            file_path=str(file_path),
            doc_type=ext.lstrip("."),
            symbol_count=len(chunks),
            chunk_count=len(chunks),
            last_indexed_time=time.time()
        ))

        return chunks
