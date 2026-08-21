"""
Trusted Anchor Abstraction & Anchor Provider Contracts (v1.0.0)
Phase 4.10.6 — Immutable Evidence Ledger Infrastructure
"""

from __future__ import annotations
import dataclasses
from dataclasses import dataclass, field
from enum import Enum
import hashlib
import json
import os
import uuid
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional, Tuple

# pyrefly: ignore [missing-import]
from verification.evidence_manifest import canonicalize_dict


class AnchorType(str, Enum):
    LOCAL_REPOSITORY = "LOCAL_REPOSITORY"  # Explicitly local/repository level; NOT external immutability
    GIT_COMMIT_TREE = "GIT_COMMIT_TREE"
    SIGNED_EXTERNAL_CHECKPOINT = "SIGNED_EXTERNAL_CHECKPOINT"
    EXTERNAL_TRANSPARENCY_LOG = "EXTERNAL_TRANSPARENCY_LOG"
    WORM_OBJECT_STORE = "WORM_OBJECT_STORE"
    EXTERNAL_ANCHOR_SIMULATION = "EXTERNAL_ANCHOR_SIMULATION"


class AnchorError(Exception):
    """Base exception for anchor operations."""
    pass


class AnchorMissingError(AnchorError):
    """Raised when an anchor file is required but missing."""
    pass


class AnchorMismatchError(AnchorError):
    """Raised when reconstructed state fails to match anchor."""
    pass


@dataclass
class LedgerAnchor:
    anchor_id: str
    anchor_type: AnchorType
    ledger_id: str
    genesis_hash: str
    ledger_root_hash: str
    last_sequence_id: int
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    provenance_metadata: Dict[str, Any] = field(default_factory=dict)
    anchor_sha256: Optional[str] = None

    def to_dict(self, include_sha256: bool = True) -> Dict[str, Any]:
        return {
            "anchor_id": self.anchor_id,
            "anchor_type": self.anchor_type.value,
            "ledger_id": self.ledger_id,
            "genesis_hash": self.genesis_hash,
            "ledger_root_hash": self.ledger_root_hash,
            "last_sequence_id": self.last_sequence_id,
            "created_at": self.created_at,
            "provenance_metadata": self.provenance_metadata,
            "anchor_sha256": self.anchor_sha256 if include_sha256 else None,
        }

    def canonical_bytes(self) -> bytes:
        d = self.to_dict(include_sha256=False)
        return canonicalize_dict(d)

    def seal(self) -> LedgerAnchor:
        cb = self.canonical_bytes()
        self.anchor_sha256 = hashlib.sha256(cb).hexdigest()
        return self


class TrustedAnchorProvider:
    """Abstract interface for anchor management."""

    def create_anchor(
        self,
        ledger_id: str,
        genesis_hash: str,
        ledger_root_hash: str,
        last_sequence_id: int,
        anchor_type: AnchorType = AnchorType.LOCAL_REPOSITORY,
        provenance_metadata: Optional[Dict[str, Any]] = None,
    ) -> LedgerAnchor:
        raise NotImplementedError

    def verify_anchor(
        self,
        anchor: LedgerAnchor,
        reconstructed_genesis_hash: str,
        reconstructed_root_hash: str,
        reconstructed_last_sequence_id: int,
    ) -> Tuple[bool, List[str]]:
        raise NotImplementedError

    def save_anchor(self, anchor: LedgerAnchor, target_path: str) -> str:
        raise NotImplementedError

    def load_anchor(self, source_path: str) -> LedgerAnchor:
        raise NotImplementedError


class LocalRepositoryAnchorProvider(TrustedAnchorProvider):
    """
    Concrete Local Repository Anchor Provider.
    Explicitly marks trust_level as LOCAL_REPOSITORY (NOT external immutability).
    Does NOT silently regenerate an anchor if missing during verification.
    """

    def create_anchor(
        self,
        ledger_id: str,
        genesis_hash: str,
        ledger_root_hash: str,
        last_sequence_id: int,
        anchor_type: AnchorType = AnchorType.LOCAL_REPOSITORY,
        provenance_metadata: Optional[Dict[str, Any]] = None,
    ) -> LedgerAnchor:
        meta = provenance_metadata or {}
        meta.setdefault("trust_level", "LOCAL_REPOSITORY")
        meta.setdefault("external_immutability", "NOT_PROVEN")

        anchor = LedgerAnchor(
            anchor_id=str(uuid.uuid4()),
            anchor_type=anchor_type,
            ledger_id=ledger_id,
            genesis_hash=genesis_hash,
            ledger_root_hash=ledger_root_hash,
            last_sequence_id=last_sequence_id,
            provenance_metadata=meta,
        )
        return anchor.seal()

    def verify_anchor(
        self,
        anchor: LedgerAnchor,
        reconstructed_genesis_hash: str,
        reconstructed_root_hash: str,
        reconstructed_last_sequence_id: int,
    ) -> Tuple[bool, List[str]]:
        errors: List[str] = []

        # Check self-hash
        cb = anchor.canonical_bytes()
        expected_sha = hashlib.sha256(cb).hexdigest()
        if anchor.anchor_sha256 != expected_sha:
            errors.append(f"Anchor SHA-256 self-hash mismatch: found '{anchor.anchor_sha256}', computed '{expected_sha}'.")

        if anchor.genesis_hash != reconstructed_genesis_hash:
            errors.append(
                f"Anchor genesis_hash mismatch: anchor has '{anchor.genesis_hash}', reconstructed '{reconstructed_genesis_hash}'."
            )

        if anchor.ledger_root_hash != reconstructed_root_hash:
            errors.append(
                f"Anchor ledger_root_hash mismatch: anchor has '{anchor.ledger_root_hash}', reconstructed '{reconstructed_root_hash}'."
            )

        if anchor.last_sequence_id != reconstructed_last_sequence_id:
            errors.append(
                f"Anchor last_sequence_id mismatch: anchor has {anchor.last_sequence_id}, reconstructed {reconstructed_last_sequence_id}."
            )

        valid = len(errors) == 0
        return valid, errors

    def save_anchor(self, anchor: LedgerAnchor, target_path: str) -> str:
        os.makedirs(os.path.dirname(os.path.abspath(target_path)), exist_ok=True)
        data = anchor.to_dict()
        with open(target_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return target_path

    def load_anchor(self, source_path: str) -> LedgerAnchor:
        if not os.path.exists(source_path):
            raise AnchorMissingError(f"Anchor file missing at path '{source_path}'. Refusing to auto-generate.")

        with open(source_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        anchor = LedgerAnchor(
            anchor_id=data["anchor_id"],
            anchor_type=AnchorType(data["anchor_type"]),
            ledger_id=data["ledger_id"],
            genesis_hash=data["genesis_hash"],
            ledger_root_hash=data["ledger_root_hash"],
            last_sequence_id=data["last_sequence_id"],
            created_at=data.get("created_at", ""),
            provenance_metadata=data.get("provenance_metadata", {}),
            anchor_sha256=data.get("anchor_sha256"),
        )
        return anchor
