"""
Knowledge & Memory Engine Package for Universal AI Software Factory.
"""
from .document_parser import DocumentParser, DocumentNode
from .code_parser import CodeParser, CodeSymbol, ParsedCodeFile
from .semantic_chunker import SemanticChunker, KnowledgeChunk
from .embedding_manager import BaseEmbeddingAdapter, DefaultDeterministicEmbeddingAdapter, EmbeddingManager
from .vector_store import BaseVectorStore, InMemoryVectorStore, VectorRecord, VectorSearchResult
from .graph_memory import GraphNode, GraphEdge, GraphMemory
from .retrieval_engine import RetrievalEngine, KnowledgeItem
from .context_builder import ContextBuilder, BuiltContext
from .project_snapshot import SnapshotFileRecord, ProjectSnapshot, ProjectSnapshotManager
from .incremental_indexer import IncrementalDiff, IncrementalIndexer
from .file_watcher import FileChangeEvent, FileWatcher
from .cache import KnowledgeCache
from .metadata_registry import FileMetadata, MetadataRegistry
from .knowledge_indexer import KnowledgeIndexer
from .knowledge_engine import KnowledgeEngine

__all__ = [
    "DocumentParser",
    "DocumentNode",
    "CodeParser",
    "CodeSymbol",
    "ParsedCodeFile",
    "SemanticChunker",
    "KnowledgeChunk",
    "BaseEmbeddingAdapter",
    "DefaultDeterministicEmbeddingAdapter",
    "EmbeddingManager",
    "BaseVectorStore",
    "InMemoryVectorStore",
    "VectorRecord",
    "VectorSearchResult",
    "GraphNode",
    "GraphEdge",
    "GraphMemory",
    "RetrievalEngine",
    "KnowledgeItem",
    "ContextBuilder",
    "BuiltContext",
    "SnapshotFileRecord",
    "ProjectSnapshot",
    "ProjectSnapshotManager",
    "IncrementalDiff",
    "IncrementalIndexer",
    "FileChangeEvent",
    "FileWatcher",
    "KnowledgeCache",
    "FileMetadata",
    "MetadataRegistry",
    "KnowledgeIndexer",
    "KnowledgeEngine"
]
