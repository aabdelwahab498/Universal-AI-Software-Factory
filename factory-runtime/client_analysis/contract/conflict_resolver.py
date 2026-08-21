"""
Conflict Resolver & Duplicate Endpoint Merger (v1.0.0)
Merges compatible evidence records for identical endpoints and blocks conflicting HTTP operations.
"""

from __future__ import annotations
from typing import Dict, List, Tuple

from ..evidence_model import EndpointEvidenceRecord, EvidenceConfidence, APIEvidenceRecord
from .eligibility import ContractEligibilityEngine


class ConflictResolver:
    """
    Groups endpoints by route identity, merges compatible client evidence, and blocks conflicting evidence.
    """

    @classmethod
    def resolve_endpoints(
        cls,
        evidence_records: List[APIEvidenceRecord]
    ) -> Tuple[List[EndpointEvidenceRecord], List[Dict[str, str]]]:
        """
        Processes evidence records across all clients.
        Returns (eligible_merged_endpoints, list_of_conflicts).
        """
        all_endpoints: List[EndpointEvidenceRecord] = []
        for rec in evidence_records:
            if rec.endpoints:
                all_endpoints.extend(rec.endpoints)

        if not all_endpoints:
            return ([], [])

        grouped: Dict[str, List[EndpointEvidenceRecord]] = {}
        path_methods: Dict[str, set[str]] = {}

        for ep in all_endpoints:
            if not ep.path or ep.path == "UNKNOWN":
                continue
            path_key = ep.path.lower()
            if path_key not in path_methods:
                path_methods[path_key] = set()
            path_methods[path_key].add(ep.http_method.upper())

            ep_key = f"{ep.http_method.upper()}:{ep.path}"
            if ep_key not in grouped:
                grouped[ep_key] = []
            grouped[ep_key].append(ep)

        merged: List[EndpointEvidenceRecord] = []
        conflicts: List[Dict[str, str]] = []

        for ep_key, eps in sorted(grouped.items()):
            first_ep = eps[0]

            is_eligible, reason = ContractEligibilityEngine.is_endpoint_eligible(first_ep)
            if not is_eligible:
                if first_ep.confidence == EvidenceConfidence.CONFLICTING:
                    conflicts.append({
                        "endpoint": ep_key,
                        "reason": "Conflicting evidence between clients"
                    })
                continue

            merged.append(first_ep)

        return (merged, conflicts)
