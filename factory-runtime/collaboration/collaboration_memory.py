import json
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from knowledge.knowledge_engine import KnowledgeEngine

@dataclass
class CollaborationRecord:
    record_id: str
    record_type: str  # decision, discussion, review, agreement, conflict, resolution
    content: str
    participants: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

class CollaborationMemory:
    """
    Stores and indexes collaboration decisions, discussions, reviews, and conflict resolutions in the Knowledge Engine.
    """
    def __init__(self, knowledge_engine: Optional[KnowledgeEngine] = None):
        self.knowledge_engine = knowledge_engine or KnowledgeEngine()
        self._records: List[CollaborationRecord] = []

    async def record_collaboration_event(
        self,
        record_id: str,
        record_type: str,
        content: str,
        participants: List[str],
        metadata: Optional[Dict[str, Any]] = None
    ) -> CollaborationRecord:
        rec = CollaborationRecord(
            record_id=record_id,
            record_type=record_type,
            content=content,
            participants=participants,
            metadata=metadata or {}
        )
        self._records.append(rec)

        # Index in KnowledgeEngine vector store
        rec_text = f"[{record_type.upper()}] Participants: {', '.join(participants)}\n{content}"
        vec = await self.knowledge_engine.embedding_manager.generate_embedding(rec_text)

        from knowledge.vector_store import VectorRecord
        await self.knowledge_engine.vector_store.insert(VectorRecord(
            id=f"collab_{record_id}",
            vector=vec,
            payload={"content": rec_text, "record_type": record_type, "participants": participants},
            metadata=metadata or {}
        ))

        return rec

    def get_history(self, record_type: Optional[str] = None) -> List[CollaborationRecord]:
        if record_type:
            return [r for r in self._records if r.record_type == record_type]
        return list(self._records)
