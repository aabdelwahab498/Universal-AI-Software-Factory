"""
Business Memory (v1.0.0)
Indexes financial business telemetry: ROI, MRR, ARR, burn rate, pricing tiers, and market success ratings.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.knowledge_engine.models import BusinessKnowledge


class BusinessMemory:
    """
    Stores historical business performance and economic outcomes.
    """

    def __init__(self) -> None:
        self.records: Dict[str, BusinessKnowledge] = {}

    def store_business(self, biz: BusinessKnowledge) -> None:
        self.records[biz.biz_id] = biz

    def find_records_by_model(self, model: str) -> List[BusinessKnowledge]:
        return [b for b in self.records.values() if b.monetization_model.lower() == model.lower()]

    def list_all_business(self) -> List[BusinessKnowledge]:
        return list(self.records.values())
