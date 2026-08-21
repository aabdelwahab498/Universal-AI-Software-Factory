# factory-corporation/corporate_brain/corporate_brain.py
"""Corporate Brain - Unified Queryable Corporate Memory & Intelligence Network."""

from __future__ import annotations
import uuid
import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field


@dataclass
class CorporateBrainRecord:
    record_id: str
    knowledge_domain: str  # ARCHITECTURE, PATTERN, PROMPT, DECISION, FINANCIAL, MARKET, CUSTOMER, METRIC
    title: str
    content: Dict[str, Any]
    tags: List[str] = field(default_factory=list)
    relevance_score: float = 1.0
    created_at: float = field(default_factory=time.time)


class CorporateBrain:
    """Master queryable Corporate Brain unifying all organizational knowledge, libraries, and intelligence."""

    def __init__(self) -> None:
        self._brain_records: Dict[str, CorporateBrainRecord] = {}
        self._seed_corporate_libraries()

    def _seed_corporate_libraries(self) -> None:
        default_entries = [
            ("ARCHITECTURE", "Clean Microservices Pattern", {"layering": "Domain, Application, Infrastructure, API"}, ["architecture", "microservices"]),
            ("PATTERN", "Redis Caching Layer", {"ttl": 3600, "policy": "LRU"}, ["performance", "redis"]),
            ("PROMPT", "Structured DDL Generation Prompt", {"version": "2.1", "output_format": "SQL"}, ["prompts", "database"]),
            ("DECISION", "PostgreSQL + FastAPI Stack Selection", {"status": "APPROVED", "reason": "High performance & typing"}, ["adr", "backend"]),
            ("FINANCIAL", "85% Target Gross Margin Policy", {"min_margin": 85.0}, ["finance", "margin"]),
            ("MARKET", "B2B SaaS Growth Trend 2026", {"cagr": 24.5}, ["market", "saas"]),
            ("CUSTOMER", "Solo Founder Persona Profile", {"pain_point": "High engineering cost"}, ["customer", "persona"])
        ]
        for domain, title, content, tags in default_entries:
            self.store_record(domain, title, content, tags)

    def store_record(
        self,
        domain: str,
        title: str,
        content: Dict[str, Any],
        tags: Optional[List[str]] = None,
        relevance: float = 1.0
    ) -> CorporateBrainRecord:
        record_id = f"cb-{uuid.uuid4().hex[:12]}"
        record = CorporateBrainRecord(
            record_id=record_id,
            knowledge_domain=domain.upper(),
            title=title,
            content=content,
            tags=tags or [],
            relevance_score=relevance
        )
        self._brain_records[record_id] = record
        return record

    def query_brain(self, query: str, domain: Optional[str] = None) -> List[CorporateBrainRecord]:
        q_lower = query.lower()
        results: List[CorporateBrainRecord] = []
        for rec in self._brain_records.values():
            if domain and rec.knowledge_domain != domain.upper():
                continue
            if q_lower in rec.title.lower() or any(q_lower in tag.lower() for tag in rec.tags):
                results.append(rec)
            elif any(q_lower in str(v).lower() for v in rec.content.values()):
                results.append(rec)
        results.sort(key=lambda r: r.relevance_score, reverse=True)
        return results

    def get_brain_summary(self) -> Dict[str, Any]:
        domains = set(r.knowledge_domain for r in self._brain_records.values())
        return {
            "total_brain_records": len(self._brain_records),
            "domains_count": len(domains),
            "available_domains": list(domains),
            "status": "CORPORATE_BRAIN_ONLINE"
        }
