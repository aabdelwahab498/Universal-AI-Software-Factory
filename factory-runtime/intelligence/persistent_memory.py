# factory-runtime/intelligence/persistent_memory.py
"""Persistent Intelligence Memory - Multi-Domain Organizational Knowledge Store."""

from __future__ import annotations
import os
import uuid
import json
import sqlite3
import time
from typing import Dict, List, Any, Optional
from pathlib import Path
from dataclasses import dataclass, field


@dataclass
class IntelligenceRecord:
    record_id: str
    category: str  # HISTORY, ARCHITECTURE, DECISION, ARTIFACT, FAILURE, PATTERN, PREFERENCE, KNOWLEDGE
    project_id: str
    key_concept: str
    content: Dict[str, Any]
    tags: List[str] = field(default_factory=list)
    relevance_weight: float = 1.0
    created_at: float = field(default_factory=time.time)
    tenant_id: str = "TNT-DEFAULT"


class PersistentIntelligenceMemory:
    """Persistent SQLite store for multi-domain engineering knowledge, past failures, patterns, and preferences."""

    def __init__(self, db_path: Optional[str] = None) -> None:
        if not db_path:
            base_dir = Path(__file__).resolve().parent.parent.parent / "factory-engineering" / "data"
            base_dir.mkdir(parents=True, exist_ok=True)
            db_path = str(base_dir / "persistent_intelligence.db")

        self.db_path = db_path
        self._init_tables()
        self._seed_default_engineering_knowledge()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_tables(self) -> None:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS intelligence_memory (
                    record_id TEXT PRIMARY KEY,
                    category TEXT NOT NULL,
                    project_id TEXT NOT NULL,
                    key_concept TEXT NOT NULL,
                    content TEXT NOT NULL,
                    tags TEXT NOT NULL,
                    relevance_weight REAL DEFAULT 1.0,
                    created_at REAL NOT NULL,
                    tenant_id TEXT DEFAULT 'global'
                );
            """)
            cursor.execute("PRAGMA table_info(intelligence_memory)")
            cols = [row["name"] for row in cursor.fetchall()]
            if "tenant_id" not in cols:
                cursor.execute("ALTER TABLE intelligence_memory ADD COLUMN tenant_id TEXT DEFAULT 'global'")
            conn.commit()

    def _seed_default_engineering_knowledge(self) -> None:
        with self._get_connection() as conn:
            row = conn.cursor().execute("SELECT COUNT(*) as cnt FROM intelligence_memory").fetchone()
            if row and row["cnt"] > 0:
                return

        default_knowledge = [
            ("KNOWLEDGE", "global", "Clean Architecture Pattern", {"description": "Separate Domain, Infrastructure, Application and API layers.", "best_practice": "Use Dependency Inversion"}, ["architecture", "clean_code"]),
            ("PATTERN", "global", "FastAPI + Pydantic Schema Pattern", {"description": "Use Pydantic v2 schemas for request validation.", "best_practice": "Define explicit response_model"}, ["backend", "fastapi"]),
            ("PREFERENCE", "global", "Python Type Hints Standard", {"description": "Use strict Python typing across all interfaces.", "best_practice": "Add from __future__ import annotations"}, ["code_style", "typing"]),
            ("FAILURE", "global", "Unhandled SQLite Lock Exception", {"cause": "Unclosed SQLite connection in multi-threaded run", "fix": "Use context manager with explicit commit"}, ["database", "sqlite", "bugs"])
        ]
        for cat, pid, concept, content, tags in default_knowledge:
            self.save_record(category=cat, project_id=pid, key_concept=concept, content=content, tags=tags, tenant_id="global")

    def save_record(
        self,
        category: str,
        project_id: str,
        key_concept: str,
        content: Dict[str, Any],
        tags: Optional[List[str]] = None,
        relevance_weight: float = 1.0,
        tenant_id: str = "TNT-DEFAULT"
    ) -> IntelligenceRecord:
        record_id = f"intel-{uuid.uuid4().hex[:10]}"
        created_at = time.time()
        tags_list = tags or []
        tid = tenant_id.strip() if tenant_id else "TNT-DEFAULT"

        with self._get_connection() as conn:
            conn.cursor().execute(
                "INSERT INTO intelligence_memory (record_id, category, project_id, key_concept, content, tags, relevance_weight, created_at, tenant_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (record_id, category.upper(), project_id, key_concept, json.dumps(content), json.dumps(tags_list), relevance_weight, created_at, tid)
            )
            conn.commit()

        return IntelligenceRecord(
            record_id=record_id,
            category=category.upper(),
            project_id=project_id,
            key_concept=key_concept,
            content=content,
            tags=tags_list,
            relevance_weight=relevance_weight,
            created_at=created_at,
            tenant_id=tid
        )

    def query_memory(
        self,
        query: str,
        category: Optional[str] = None,
        project_id: Optional[str] = None,
        limit: int = 10,
        tenant_id: Optional[str] = None
    ) -> List[IntelligenceRecord]:
        q_lower = query.lower()
        results: List[IntelligenceRecord] = []
        tid = tenant_id.strip() if tenant_id else None

        with self._get_connection() as conn:
            rows = conn.cursor().execute("SELECT * FROM intelligence_memory ORDER BY created_at DESC").fetchall()
            for r in rows:
                rec_tid = r["tenant_id"] if "tenant_id" in r.keys() else "global"
                if tid is not None and rec_tid not in (tid, "global"):
                    continue

                if category and r["category"] != category.upper():
                    continue
                if project_id and r["project_id"] not in (project_id, "global"):
                    continue

                concept = r["key_concept"]
                content_str = r["content"]
                tags = json.loads(r["tags"])

                if (q_lower in concept.lower() or
                    any(q_lower in tag.lower() for tag in tags) or
                    q_lower in content_str.lower()):
                    results.append(IntelligenceRecord(
                        record_id=r["record_id"],
                        category=r["category"],
                        project_id=r["project_id"],
                        key_concept=r["key_concept"],
                        content=json.loads(content_str),
                        tags=tags,
                        relevance_weight=r["relevance_weight"],
                        created_at=r["created_at"],
                        tenant_id=rec_tid
                    ))

        results.sort(key=lambda x: x.relevance_weight, reverse=True)
        return results[:limit]

    def delete_record(self, record_id: str, tenant_id: Optional[str] = None) -> bool:
        with self._get_connection() as conn:
            row = conn.cursor().execute("SELECT * FROM intelligence_memory WHERE record_id = ?", (record_id,)).fetchone()
            if not row:
                return False
            rec_tid = row["tenant_id"] if "tenant_id" in row.keys() else "global"
            if tenant_id is not None and rec_tid != tenant_id:
                raise PermissionError(f"Cross-tenant intelligence memory deletion denied for '{record_id}'.")

            conn.cursor().execute("DELETE FROM intelligence_memory WHERE record_id = ?", (record_id,))
            conn.commit()
            return True
