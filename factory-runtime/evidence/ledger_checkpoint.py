"""
Signed External Checkpoint & Anchor Provider (v1.0.0)
Phase 4.10.8 — External Trusted Anchor Implementation
"""

from __future__ import annotations
import dataclasses
from dataclasses import dataclass, field
import hashlib
import json
import os
import uuid
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional, Tuple

# pyrefly: ignore [missing-import]
from verification.evidence_manifest import canonicalize_dict
# pyrefly: ignore [missing-import]
from .ledger_anchor import AnchorType, LedgerAnchor, TrustedAnchorProvider, AnchorError, AnchorMissingError, AnchorMismatchError
# pyrefly: ignore [missing-import]
from .ledger_key_management import TrustedSigningKeyProvider, TrustedKeyRegistry, PublicKeyInfo


class CheckpointError(AnchorError):
    """Base exception for checkpoint operations."""
    pass


class TrustedAnchorMutationError(CheckpointError):
    """Raised when an attempt is made to replace or mutate an established trusted checkpoint."""
    pass


@dataclass
class LedgerCheckpoint:
    checkpoint_id: str
    ledger_id: str
    genesis_hash: str
    ledger_root_hash: str
    last_sequence_id: int
    checkpoint_version: str = "1.0.0"
    canonicalization_version: str = "1.0.0"
    hash_algorithm: str = "sha256"
    signature_algorithm: str = "rsa-1024-sha256"
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    key_id: str = ""
    provenance_metadata: Dict[str, Any] = field(default_factory=dict)
    signature: Optional[str] = None

    def to_dict(self, include_signature: bool = True) -> Dict[str, Any]:
        return {
            "checkpoint_id": self.checkpoint_id,
            "ledger_id": self.ledger_id,
            "genesis_hash": self.genesis_hash,
            "ledger_root_hash": self.ledger_root_hash,
            "last_sequence_id": self.last_sequence_id,
            "checkpoint_version": self.checkpoint_version,
            "canonicalization_version": self.canonicalization_version,
            "hash_algorithm": self.hash_algorithm,
            "signature_algorithm": self.signature_algorithm,
            "created_at": self.created_at,
            "key_id": self.key_id,
            "provenance_metadata": self.provenance_metadata,
            "signature": self.signature if include_signature else None,
        }

    def canonical_bytes(self) -> bytes:
        d = self.to_dict(include_signature=False)
        return canonicalize_dict(d)

    def seal(self, signature_hex: str) -> LedgerCheckpoint:
        self.signature = signature_hex
        return self


class ExternalSignedAnchorProvider(TrustedAnchorProvider):
    """
    Provider for Externally Signed Cryptographic Checkpoints.
    Binds ledger root to trusted key signature outside local workspace.
    """

    def create_checkpoint(
        self,
        ledger_id: str,
        genesis_hash: str,
        ledger_root_hash: str,
        last_sequence_id: int,
        signing_key_provider: TrustedSigningKeyProvider,
        provenance_metadata: Optional[Dict[str, Any]] = None,
    ) -> LedgerCheckpoint:
        meta = provenance_metadata or {}
        meta.setdefault("trust_level", "SIGNED_EXTERNAL_CHECKPOINT")
        meta.setdefault("external_immutability", "IMPLEMENTED")

        checkpoint = LedgerCheckpoint(
            checkpoint_id=str(uuid.uuid4()),
            ledger_id=ledger_id,
            genesis_hash=genesis_hash,
            ledger_root_hash=ledger_root_hash,
            last_sequence_id=last_sequence_id,
            key_id=signing_key_provider.key_id,
            provenance_metadata=meta,
        )
        cb = checkpoint.canonical_bytes()
        sig_hex = signing_key_provider.sign(cb)
        return checkpoint.seal(sig_hex)

    def verify_checkpoint(
        self,
        checkpoint: LedgerCheckpoint,
        reconstructed_genesis_hash: str,
        reconstructed_root_hash: str,
        reconstructed_last_sequence_id: int,
        key_registry: TrustedKeyRegistry,
    ) -> Tuple[bool, List[str]]:
        errors: List[str] = []

        # Check 1: Key identity in registry
        if not key_registry.is_key_trusted(checkpoint.key_id):
            errors.append(f"ANCHOR_KEY_MISMATCH: Key ID '{checkpoint.key_id}' is not in TrustedKeyRegistry.")
            return False, errors

        # Check 2: Signature verification over canonical bytes
        cb = checkpoint.canonical_bytes()
        if not checkpoint.signature:
            errors.append("ANCHOR_SIGNATURE_INVALID: Checkpoint contains no signature.")
            return False, errors

        sig_valid = key_registry.verify_signature(
            key_id=checkpoint.key_id, message_bytes=cb, signature_hex=checkpoint.signature
        )
        if not sig_valid:
            errors.append("ANCHOR_SIGNATURE_INVALID: Digital signature verification failed.")
            return False, errors

        # Check 3: Genesis match
        if checkpoint.genesis_hash != reconstructed_genesis_hash:
            errors.append(
                f"ANCHOR_GENESIS_MISMATCH: Checkpoint has '{checkpoint.genesis_hash}', reconstructed '{reconstructed_genesis_hash}'."
            )

        # Check 4: Sequence match / Rollback detection
        if checkpoint.last_sequence_id != reconstructed_last_sequence_id:
            errors.append(
                f"ANCHOR_ROLLBACK_DETECTED: Checkpoint sequence {checkpoint.last_sequence_id} != reconstructed {reconstructed_last_sequence_id}."
            )

        # Check 5: Root match
        if checkpoint.ledger_root_hash != reconstructed_root_hash:
            errors.append(
                f"ANCHOR_ROOT_MISMATCH: Checkpoint has '{checkpoint.ledger_root_hash}', reconstructed '{reconstructed_root_hash}'."
            )

        valid = len(errors) == 0
        return valid, errors

    def publish_checkpoint(self, checkpoint: LedgerCheckpoint, target_path: str) -> str:
        if os.path.exists(target_path):
            # Check for immutable mutation attempt
            with open(target_path, "r", encoding="utf-8") as f:
                existing = json.load(f)
            if existing.get("checkpoint_id") == checkpoint.checkpoint_id or existing.get("ledger_id") == checkpoint.ledger_id:
                if existing.get("signature") != checkpoint.signature or existing.get("ledger_root_hash") != checkpoint.ledger_root_hash:
                    raise TrustedAnchorMutationError("Cannot mutate or overwrite established trusted checkpoint.")

        os.makedirs(os.path.dirname(os.path.abspath(target_path)), exist_ok=True)
        data = checkpoint.to_dict()
        with open(target_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return target_path

    def load_checkpoint(self, source_path: str) -> LedgerCheckpoint:
        if not os.path.exists(source_path):
            raise AnchorMissingError(f"Checkpoint file missing at path '{source_path}'.")

        with open(source_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        checkpoint = LedgerCheckpoint(
            checkpoint_id=data["checkpoint_id"],
            ledger_id=data["ledger_id"],
            genesis_hash=data["genesis_hash"],
            ledger_root_hash=data["ledger_root_hash"],
            last_sequence_id=data["last_sequence_id"],
            checkpoint_version=data.get("checkpoint_version", "1.0.0"),
            canonicalization_version=data.get("canonicalization_version", "1.0.0"),
            hash_algorithm=data.get("hash_algorithm", "sha256"),
            signature_algorithm=data.get("signature_algorithm", "rsa-1024-sha256"),
            created_at=data.get("created_at", ""),
            key_id=data.get("key_id", ""),
            provenance_metadata=data.get("provenance_metadata", {}),
            signature=data.get("signature"),
        )
        return checkpoint
