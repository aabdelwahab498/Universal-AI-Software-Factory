import time
import asyncio
from pathlib import Path
from typing import Dict, Any, List, Optional

from events.event_bus import (
    EventBus,
    KnowledgeIndexed,
    KnowledgeUpdated,
    KnowledgeDeleted,
    KnowledgeRetrieved,
    ContextBuilt,
    SnapshotCreated,
    SnapshotRestored,
    IncrementalIndexCompleted,
    GraphUpdated
)

from .embedding_manager import EmbeddingManager
from .vector_store import BaseVectorStore, InMemoryVectorStore
from .graph_memory import GraphMemory
from .metadata_registry import MetadataRegistry
from .knowledge_indexer import KnowledgeIndexer
from .retrieval_engine import RetrievalEngine, KnowledgeItem
from .context_builder import ContextBuilder, BuiltContext
from .project_snapshot import ProjectSnapshotManager, ProjectSnapshot
from .incremental_indexer import IncrementalIndexer
from .file_watcher import FileWatcher
from .cache import KnowledgeCache

class KnowledgeEngine:
    """
    Master Gateway & Facade for the Knowledge & Memory Engine (Runtime v0.8.0).
    Orchestrates project indexing, hybrid retrieval, graph memory, context building, snapshots, and telemetry events.
    """
    def __init__(
        self,
        event_bus: Optional[EventBus] = None,
        vector_store: Optional[BaseVectorStore] = None,
        workspace_root: Optional[Path] = None
    ):
        self.workspace_root = workspace_root or Path(__file__).resolve().parent.parent.parent
        self.event_bus = event_bus or EventBus()

        self.embedding_manager = EmbeddingManager()
        self.vector_store = vector_store or InMemoryVectorStore()
        self.graph_memory = GraphMemory()
        self.metadata_registry = MetadataRegistry()

        self.indexer = KnowledgeIndexer(
            vector_store=self.vector_store,
            embedding_manager=self.embedding_manager,
            graph_memory=self.graph_memory,
            metadata_registry=self.metadata_registry
        )

        self.retrieval_engine = RetrievalEngine(
            vector_store=self.vector_store,
            embedding_manager=self.embedding_manager,
            graph_memory=self.graph_memory
        )

        self.context_builder = ContextBuilder()
        self.snapshot_manager = ProjectSnapshotManager()
        self.incremental_indexer = IncrementalIndexer()
        self.file_watcher = FileWatcher()
        self.cache = KnowledgeCache()

    async def index_project(self, project_dir: Path, glob_pattern: str = "**/*") -> List[str]:
        if not project_dir.exists():
            return []

        indexed_files = []
        target_files = [p for p in project_dir.glob(glob_pattern) if p.is_file() and not any(part.startswith(".") for part in p.parts)]

        diff = self.incremental_indexer.get_incremental_diff(target_files)

        for p in diff.added + diff.modified:
            chunks = await self.indexer.index_file(p)
            indexed_files.append(str(p))

        self.incremental_indexer.commit_indexing(target_files)

        self.event_bus.publish_sync(KnowledgeIndexed(payload={"count": len(indexed_files), "project_dir": str(project_dir)}))
        self.event_bus.publish_sync(IncrementalIndexCompleted(payload={"added": len(diff.added), "modified": len(diff.modified)}))

        return indexed_files

    async def query_knowledge(
        self,
        query: str,
        top_k: int = 5,
        metadata_filter: Optional[Dict[str, Any]] = None
    ) -> List[KnowledgeItem]:
        cached = self.cache.get(f"query:{query}:{top_k}")
        if cached:
            return cached

        results = await self.retrieval_engine.search(query, top_k=top_k, metadata_filter=metadata_filter)
        self.cache.set(f"query:{query}:{top_k}", results)

        self.event_bus.publish_sync(KnowledgeRetrieved(payload={"query": query, "result_count": len(results)}))
        return results

    async def build_task_context(
        self,
        query: str,
        token_budget: int = 4096,
        top_k: int = 5
    ) -> BuiltContext:
        items = await self.query_knowledge(query, top_k=top_k)
        built = self.context_builder.build_context(items, token_budget=token_budget)

        self.event_bus.publish_sync(ContextBuilt(payload={"tokens": built.total_tokens_estimated, "truncated": built.truncated}))
        return built

    def create_snapshot(self, snapshot_id: str, files: Dict[str, str], description: str = "") -> ProjectSnapshot:
        snap = self.snapshot_manager.create_snapshot(snapshot_id, files, description)
        self.event_bus.publish_sync(SnapshotCreated(payload={"snapshot_id": snapshot_id}))
        return snap
