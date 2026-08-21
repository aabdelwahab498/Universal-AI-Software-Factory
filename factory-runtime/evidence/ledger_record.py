"""
Ledger Record & Deterministic Root Formula (v1.0.0)
Phase 4.10.6 — Immutable Evidence Ledger Infrastructure
"""

from __future__ import annotations
import dataclasses
from dataclasses import dataclass, field
import hashlib
import json
from datetime import datetime, timezone
from typing import Dict, Any, Optional

from verification.evidence_manifest import EvidenceManifest, canonicalize_dict


def compute_genesis_root_hash(ledger_id: str, genesis_evidence_hash: str) -> str:
    """
    Computes initial ledger root R0 for genesis record.
    Formula: SHA256("GENESIS:" + ledger_id + ":" + genesis_evidence_hash)
    """
    raw = f"GENESIS:{ledger_id}:{genesis_evidence_hash}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def compute_next_root_hash(previous_root_hash: str, chain_hash: str, sequence_id: int) -> str:
    """
    Computes sequential ledger root R_k from R_{k-1} and record chain_hash.
    Formula: SHA256(previous_root_hash + ":" + chain_hash + ":" + str(sequence_id))
    """
    raw = f"{previous_root_hash}:{chain_hash}:{sequence_id}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


@dataclass
class LedgerRecord:
    sequence_id: int
    ledger_id: str
    manifest_dict: Dict[str, Any]
    evidence_hash: str
    previous_hash: Optional[str]
    chain_hash: str
    ledger_root_hash: str
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    record_sha256: Optional[str] = None

    def to_dict(self, include_record_sha256: bool = True) -> Dict[str, Any]:
        return {
            "sequence_id": self.sequence_id,
            "ledger_id": self.ledger_id,
            "manifest_dict": self.manifest_dict,
            "evidence_hash": self.evidence_hash,
            "previous_hash": self.previous_hash,
            "chain_hash": self.chain_hash,
            "ledger_root_hash": self.ledger_root_hash,
            "timestamp": self.timestamp,
            "record_sha256": self.record_sha256 if include_record_sha256 else None,
        }

    def canonical_bytes(self) -> bytes:
        """Serializes record to canonical UTF-8 JSON bytes with record_sha256 set to None."""
        d = self.to_dict(include_record_sha256=False)
        return canonicalize_dict(d)

    def seal(self) -> LedgerRecord:
        """Computes self-hashing record_sha256 over canonical record bytes."""
        cb = self.canonical_bytes()
        self.record_sha256 = hashlib.sha256(cb).hexdigest()
        return self
