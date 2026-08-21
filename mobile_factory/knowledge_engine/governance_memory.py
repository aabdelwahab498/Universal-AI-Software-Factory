"""
Governance Memory (v1.0.0)
Indexes policy violations, architecture drift, security vulnerabilities, and compliance audit findings.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.knowledge_engine.models import GovernanceKnowledge


class GovernanceMemory:
    """
    Stores historical governance and compliance audit telemetry.
    """

    def __init__(self) -> None:
        self.governance_records: Dict[str, GovernanceKnowledge] = {}

    def store_governance(self, gov: GovernanceKnowledge) -> None:
        self.governance_records[gov.gov_id] = gov

    def find_records_by_standard(self, standard: str) -> List[GovernanceKnowledge]:
        return [g for g in self.governance_records.values() if g.compliance_standard.lower() == standard.lower()]

    def list_all_governance(self) -> List[GovernanceKnowledge]:
        return list(self.governance_records.values())
