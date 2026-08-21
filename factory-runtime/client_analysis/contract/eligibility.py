"""
Contract Evidence Eligibility Engine (v1.0.0)
Evaluates APIEvidenceRecord and EndpointEvidenceRecord eligibility for OpenAPI emission.
"""

from __future__ import annotations
from typing import Tuple

from ..evidence_model import EvidenceConfidence, EndpointEvidenceRecord


class ContractEligibilityEngine:
    """
    Determines whether evidence is eligible for automatic OpenAPI contract generation.
    """

    @staticmethod
    def is_endpoint_eligible(endpoint: EndpointEvidenceRecord) -> Tuple[bool, str]:
        """
        Returns (is_eligible, reason).
        """
        if not endpoint or not endpoint.path or endpoint.path == "UNKNOWN":
            return (False, "Path is UNKNOWN or unresolvable")

        if endpoint.confidence == EvidenceConfidence.CONFLICTING:
            return (False, "Blocked due to conflicting evidence")

        if endpoint.confidence in [EvidenceConfidence.EXACT, EvidenceConfidence.HIGH_CONFIDENCE]:
            return (True, "Eligible with high confidence")

        if endpoint.is_path_explicit and endpoint.path.startswith("/"):
            return (True, "Eligible explicit route path")

        if endpoint.confidence == EvidenceConfidence.PARTIAL:
            return (True, "Eligible with PARTIAL warning")

        return (False, f"Blocked due to low confidence: {endpoint.confidence.value}")
