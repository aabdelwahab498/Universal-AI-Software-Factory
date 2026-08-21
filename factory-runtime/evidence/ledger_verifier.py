"""
Independent Ledger Verifier & Fork Detection Engine (v1.0.0)
Phase 4.10.6 — Immutable Evidence Ledger Infrastructure
"""

from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
import hashlib
import json
import os
from typing import List, Dict, Any, Optional, Tuple, Set

# pyrefly: ignore [missing-import]
from verification.evidence_manifest import EvidenceManifest, EvidenceVerifier, canonicalize_dict
# pyrefly: ignore [missing-import]
from .ledger_record import LedgerRecord, compute_genesis_root_hash, compute_next_root_hash
# pyrefly: ignore [missing-import]
from .ledger_anchor import LocalRepositoryAnchorProvider, LedgerAnchor, AnchorMissingError, AnchorType


class LedgerVerificationStatus(str, Enum):
    VALID = "VALID"
    FORK_DETECTED = "FORK_DETECTED"
    SEQUENCE_GAP_DETECTED = "SEQUENCE_GAP_DETECTED"
    CHAIN_DISCONTINUITY = "CHAIN_DISCONTINUITY"
    TAMPERED_RECORD = "TAMPERED_RECORD"
    ANCHOR_MISMATCH = "ANCHOR_MISMATCH"
    ANCHOR_MISSING = "ANCHOR_MISSING"
    ANCHOR_KEY_MISMATCH = "ANCHOR_KEY_MISMATCH"
    ANCHOR_SIGNATURE_INVALID = "ANCHOR_SIGNATURE_INVALID"
    ANCHOR_ROLLBACK_DETECTED = "ANCHOR_ROLLBACK_DETECTED"
    TRUST_ROOT_UNAVAILABLE = "TRUST_ROOT_UNAVAILABLE"
    TRUST_ROOT_INVALID = "TRUST_ROOT_INVALID"
    TRUST_ROOT_KEY_MISMATCH = "TRUST_ROOT_KEY_MISMATCH"
    TRUST_ROOT_ID_MISMATCH = "TRUST_ROOT_ID_MISMATCH"
    TRUST_ROOT_FINGERPRINT_MISMATCH = "TRUST_ROOT_FINGERPRINT_MISMATCH"
    TRUST_ROOT_ROLLBACK = "TRUST_ROOT_ROLLBACK"
    EXTERNAL_PROOF_MISMATCH = "EXTERNAL_PROOF_MISMATCH"
    EXTERNAL_TRUST_UNAVAILABLE = "EXTERNAL_TRUST_UNAVAILABLE"
    EXTERNAL_TRUST_INVALID = "EXTERNAL_TRUST_INVALID"
    EXTERNAL_PUBLICATION_MISSING = "EXTERNAL_PUBLICATION_MISSING"
    EXTERNAL_PUBLICATION_MISMATCH = "EXTERNAL_PUBLICATION_MISMATCH"
    EXTERNAL_RECEIPT_INVALID = "EXTERNAL_RECEIPT_INVALID"
    EXTERNAL_WORM_VIOLATION = "EXTERNAL_WORM_VIOLATION"
    EXTERNAL_WORM_UNAVAILABLE = "EXTERNAL_WORM_UNAVAILABLE"
    EXTERNAL_ROLLBACK_DETECTED = "EXTERNAL_ROLLBACK_DETECTED"
    EXTERNAL_CONFLICT_DETECTED = "EXTERNAL_CONFLICT_DETECTED"
    HTTPS_REQUIRED = "HTTPS_REQUIRED"
    MALFORMED_RECORD = "MALFORMED_RECORD"
    TRUNCATED_RECORD = "TRUNCATED_RECORD"


@dataclass
class LedgerVerificationResult:
    status: LedgerVerificationStatus
    valid: bool
    records_count: int
    reconstructed_genesis_hash: Optional[str] = None
    reconstructed_ledger_root: Optional[str] = None
    reconstructed_last_sequence_id: int = -1
    errors: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "status": self.status.value,
            "valid": self.valid,
            "records_count": self.records_count,
            "reconstructed_genesis_hash": self.reconstructed_genesis_hash,
            "reconstructed_ledger_root": self.reconstructed_ledger_root,
            "reconstructed_last_sequence_id": self.reconstructed_last_sequence_id,
            "errors": self.errors,
        }


class IndependentLedgerVerifier:
    """
    Independent Zero-Trust Ledger Verifier.
    Re-computes all hashes, chain relationships, sequence IDs, and ledger roots from disk.
    Executes fork detection and anchor verification.
    """

    def __init__(self, anchor_provider: Optional[LocalRepositoryAnchorProvider] = None):
        self.anchor_provider = anchor_provider or LocalRepositoryAnchorProvider()

    def verify(
        self,
        storage_path: str,
        anchor_path: Optional[str] = None,
        checkpoint_path: Optional[str] = None,
        key_registry: Optional[Any] = None,
        external_trust_provider: Optional[Any] = None,
        publisher: Optional[Any] = None,
    ) -> LedgerVerificationResult:
        errors: List[str] = []
        if not os.path.exists(storage_path):
            return LedgerVerificationResult(
                status=LedgerVerificationStatus.MALFORMED_RECORD,
                valid=False,
                records_count=0,
                errors=[f"Storage file missing at path '{storage_path}'."],
            )

        records: List[Dict[str, Any]] = []
        try:
            with open(storage_path, "r", encoding="utf-8") as f:
                for line_idx, line in enumerate(f):
                    line_str = line.strip()
                    if not line_str:
                        continue
                    try:
                        d = json.loads(line_str)
                        records.append(d)
                    except Exception as e:
                        return LedgerVerificationResult(
                            status=LedgerVerificationStatus.MALFORMED_RECORD,
                            valid=False,
                            records_count=len(records),
                            errors=[f"Malformed JSON record at line {line_idx + 1}: {e}"],
                        )
        except Exception as e:
            return LedgerVerificationResult(
                status=LedgerVerificationStatus.MALFORMED_RECORD,
                valid=False,
                records_count=0,
                errors=[f"Failed to read storage file: {e}"],
            )

        if not records:
            return LedgerVerificationResult(
                status=LedgerVerificationStatus.VALID,
                valid=True,
                records_count=0,
                errors=[],
            )

        # Fork detection trackers
        seq_to_chain_hashes: Dict[int, Set[str]] = {}
        prev_to_children: Dict[str, Set[str]] = {}

        reconstructed_genesis_hash: Optional[str] = None
        current_root_hash: Optional[str] = None
        expected_next_sequence = 0
        previous_chain_hash: Optional[str] = None

        manifest_verifier = EvidenceVerifier()

        for idx, rec_dict in enumerate(records):
            seq_id = rec_dict.get("sequence_id")
            ledger_id = rec_dict.get("ledger_id")
            manifest_dict = rec_dict.get("manifest_dict")
            ev_hash = rec_dict.get("evidence_hash")
            prev_hash = rec_dict.get("previous_hash")
            ch_hash = rec_dict.get("chain_hash")
            stored_root_hash = rec_dict.get("ledger_root_hash")
            stored_rec_sha = rec_dict.get("record_sha256")

            if seq_id is None or not isinstance(seq_id, int) or not isinstance(ledger_id, str) or not isinstance(manifest_dict, dict) or not isinstance(ev_hash, str) or not isinstance(ch_hash, str) or not isinstance(stored_root_hash, str):
                return LedgerVerificationResult(
                    status=LedgerVerificationStatus.MALFORMED_RECORD,
                    valid=False,
                    records_count=idx,
                    errors=[f"MALFORMED_RECORD: Record at index {idx} has invalid or missing required attributes."],
                )

            ch_key = ch_hash if isinstance(ch_hash, str) else "NULL"

            # Track for fork detection
            seq_to_chain_hashes.setdefault(seq_id, set()).add(ch_key)
            if len(seq_to_chain_hashes[seq_id]) > 1:
                return LedgerVerificationResult(
                    status=LedgerVerificationStatus.FORK_DETECTED,
                    valid=False,
                    records_count=idx,
                    errors=[f"FORK_DETECTED: Multiple conflicting chain_hashes observed for sequence_id {seq_id}."],
                )

            prev_key = prev_hash if isinstance(prev_hash, str) and prev_hash else "NULL"
            prev_to_children.setdefault(prev_key, set()).add(ch_key)
            if len(prev_to_children[prev_key]) > 1:
                return LedgerVerificationResult(
                    status=LedgerVerificationStatus.FORK_DETECTED,
                    valid=False,
                    records_count=idx,
                    errors=[f"FORK_DETECTED: Multiple competing child records branching from previous_hash '{prev_key}'."],
                )

            # Check sequence monotonicity
            if seq_id != expected_next_sequence:
                return LedgerVerificationResult(
                    status=LedgerVerificationStatus.SEQUENCE_GAP_DETECTED,
                    valid=False,
                    records_count=idx,
                    errors=[f"Sequence gap detected at record {idx}: expected sequence_id {expected_next_sequence}, found {seq_id}."],
                )

            # Verify Record Self-Hash
            rec_obj = LedgerRecord(
                sequence_id=seq_id,
                ledger_id=ledger_id,
                manifest_dict=manifest_dict,
                evidence_hash=ev_hash,
                previous_hash=prev_hash,
                chain_hash=ch_hash,
                ledger_root_hash=stored_root_hash,
                timestamp=rec_dict.get("timestamp", ""),
            )
            cb = rec_obj.canonical_bytes()
            expected_rec_sha = hashlib.sha256(cb).hexdigest()
            if stored_rec_sha != expected_rec_sha:
                return LedgerVerificationResult(
                    status=LedgerVerificationStatus.TAMPERED_RECORD,
                    valid=False,
                    records_count=idx,
                    errors=[f"Record self-hash tampered at sequence_id {seq_id}: stored '{stored_rec_sha}', computed '{expected_rec_sha}'."],
                )

            # Re-compute Manifest Evidence Hash
            m_copy = dict(manifest_dict) if manifest_dict else {}
            m_copy["evidence_hash"] = None
            m_copy["chain_hash"] = None
            manifest_cb = canonicalize_dict(m_copy)
            computed_ev_hash = hashlib.sha256(manifest_cb).hexdigest()
            if ev_hash != computed_ev_hash:
                return LedgerVerificationResult(
                    status=LedgerVerificationStatus.TAMPERED_RECORD,
                    valid=False,
                    records_count=idx,
                    errors=[f"Manifest evidence_hash tampered at sequence_id {seq_id}: record has '{ev_hash}', computed '{computed_ev_hash}'."],
                )

            # Re-compute Chain Hash
            manifest_ver = m_copy.get("manifest_version", "1.0.0")
            chain_input = f"{prev_hash or 'NULL'}:{ev_hash}:{manifest_ver}"
            computed_chain_hash = hashlib.sha256(chain_input.encode("utf-8")).hexdigest()
            if ch_hash != computed_chain_hash:
                return LedgerVerificationResult(
                    status=LedgerVerificationStatus.CHAIN_DISCONTINUITY,
                    valid=False,
                    records_count=idx,
                    errors=[f"Chain hash discontinuity at sequence_id {seq_id}: record has '{ch_hash}', computed '{computed_chain_hash}'."],
                )

            # Verify Chain Linkage to previous record
            if seq_id == 0:
                if prev_hash is not None:
                    return LedgerVerificationResult(
                        status=LedgerVerificationStatus.CHAIN_DISCONTINUITY,
                        valid=False,
                        records_count=idx,
                        errors=[f"Genesis record at sequence_id 0 must have previous_hash=None, found '{prev_hash}'."],
                    )
                reconstructed_genesis_hash = ev_hash
                current_root_hash = compute_genesis_root_hash(ledger_id, ev_hash)
            else:
                if prev_hash != previous_chain_hash:
                    return LedgerVerificationResult(
                        status=LedgerVerificationStatus.CHAIN_DISCONTINUITY,
                        valid=False,
                        records_count=idx,
                        errors=[f"Chain discontinuity at sequence_id {seq_id}: record previous_hash '{prev_hash}' != previous record chain_hash '{previous_chain_hash}'."],
                    )
                if current_root_hash is None:
                    return LedgerVerificationResult(
                        status=LedgerVerificationStatus.CHAIN_DISCONTINUITY,
                        valid=False,
                        records_count=idx,
                        errors=[f"Chain discontinuity at sequence_id {seq_id}: previous root hash is None."],
                    )
                current_root_hash = compute_next_root_hash(current_root_hash, ch_hash, seq_id)

            if stored_root_hash != current_root_hash:
                return LedgerVerificationResult(
                    status=LedgerVerificationStatus.TAMPERED_RECORD,
                    valid=False,
                    records_count=idx,
                    errors=[f"Ledger root hash mismatch at sequence_id {seq_id}: record has '{stored_root_hash}', recomputed '{current_root_hash}'."],
                )

            previous_chain_hash = ch_hash
            expected_next_sequence += 1

        last_seq_id = expected_next_sequence - 1

        # Anchor Verification
        if anchor_path:
            try:
                anchor = self.anchor_provider.load_anchor(anchor_path)
            except AnchorMissingError as e:
                return LedgerVerificationResult(
                    status=LedgerVerificationStatus.ANCHOR_MISSING,
                    valid=False,
                    records_count=len(records),
                    reconstructed_genesis_hash=reconstructed_genesis_hash,
                    reconstructed_ledger_root=current_root_hash,
                    reconstructed_last_sequence_id=last_seq_id,
                    errors=[str(e)],
                )

            anchor_valid, anchor_errors = self.anchor_provider.verify_anchor(
                anchor=anchor,
                reconstructed_genesis_hash=reconstructed_genesis_hash or "",
                reconstructed_root_hash=current_root_hash or "",
                reconstructed_last_sequence_id=last_seq_id,
            )

            if not anchor_valid:
                return LedgerVerificationResult(
                    status=LedgerVerificationStatus.ANCHOR_MISMATCH,
                    valid=False,
                    records_count=len(records),
                    reconstructed_genesis_hash=reconstructed_genesis_hash,
                    reconstructed_ledger_root=current_root_hash,
                    reconstructed_last_sequence_id=last_seq_id,
                    errors=anchor_errors,
                )

        # External Signed Checkpoint Verification
        if checkpoint_path:
            # pyrefly: ignore [missing-import]
            from .ledger_checkpoint import ExternalSignedAnchorProvider
            # pyrefly: ignore [missing-import]
            from .ledger_key_management import TrustedKeyRegistry

            ckpt_provider = ExternalSignedAnchorProvider()
            registry = key_registry or TrustedKeyRegistry()

            if external_trust_provider:
                try:
                    trust_root = external_trust_provider.resolve_trust_root()
                except Exception as e:
                    status = LedgerVerificationStatus.TRUST_ROOT_UNAVAILABLE
                    err_str = str(e)
                    if "HTTPS_REQUIRED" in err_str or "PRODUCTION_MODE_REFUSES_LOCALHOST" in err_str:
                        status = LedgerVerificationStatus.HTTPS_REQUIRED
                    elif "TRUST_ROOT_ID_MISMATCH" in err_str:
                        status = LedgerVerificationStatus.TRUST_ROOT_ID_MISMATCH
                    elif "TRUST_ROOT_FINGERPRINT_MISMATCH" in err_str:
                        status = LedgerVerificationStatus.TRUST_ROOT_FINGERPRINT_MISMATCH
                    elif "TRUST_ROOT_KEY_MISMATCH" in err_str:
                        status = LedgerVerificationStatus.TRUST_ROOT_KEY_MISMATCH
                    elif "AUTHORITY_IDENTITY_MISMATCH" in err_str or "TRUST_ROOT_INVALID" in err_str:
                        status = LedgerVerificationStatus.TRUST_ROOT_INVALID

                    return LedgerVerificationResult(
                        status=status,
                        valid=False,
                        records_count=len(records),
                        reconstructed_genesis_hash=reconstructed_genesis_hash,
                        reconstructed_ledger_root=current_root_hash,
                        reconstructed_last_sequence_id=last_seq_id,
                        errors=[err_str],
                    )

                tr_valid, tr_errors = external_trust_provider.verify_trust_root(trust_root)
                if not tr_valid:
                    return LedgerVerificationResult(
                        status=LedgerVerificationStatus.TRUST_ROOT_INVALID,
                        valid=False,
                        records_count=len(records),
                        reconstructed_genesis_hash=reconstructed_genesis_hash,
                        reconstructed_ledger_root=current_root_hash,
                        reconstructed_last_sequence_id=last_seq_id,
                        errors=tr_errors,
                    )

                ext_pub = external_trust_provider.resolve_key(trust_root.active_key_id)
                if not ext_pub:
                    return LedgerVerificationResult(
                        status=LedgerVerificationStatus.TRUST_ROOT_KEY_MISMATCH,
                        valid=False,
                        records_count=len(records),
                        reconstructed_genesis_hash=reconstructed_genesis_hash,
                        reconstructed_ledger_root=current_root_hash,
                        reconstructed_last_sequence_id=last_seq_id,
                        errors=[f"TRUST_ROOT_KEY_MISMATCH: Key '{trust_root.active_key_id}' not found in external provider."],
                    )

                ext_registry = TrustedKeyRegistry()
                ext_registry.register_public_key(ext_pub)

                # Check if caller supplied key_registry contradicts external_trust_provider
                if key_registry and key_registry.is_key_trusted(trust_root.active_key_id):
                    caller_pub = key_registry.get_public_key(trust_root.active_key_id)
                    if caller_pub and caller_pub.fingerprint != ext_pub.fingerprint:
                        return LedgerVerificationResult(
                            status=LedgerVerificationStatus.TRUST_ROOT_KEY_MISMATCH,
                            valid=False,
                            records_count=len(records),
                            reconstructed_genesis_hash=reconstructed_genesis_hash,
                            reconstructed_ledger_root=current_root_hash,
                            reconstructed_last_sequence_id=last_seq_id,
                            errors=["TRUST_ROOT_KEY_MISMATCH: Caller local key_registry contradicts external trust root."],
                        )

                registry = ext_registry

            try:
                checkpoint = ckpt_provider.load_checkpoint(checkpoint_path)
            except AnchorMissingError as e:
                return LedgerVerificationResult(
                    status=LedgerVerificationStatus.ANCHOR_MISSING,
                    valid=False,
                    records_count=len(records),
                    reconstructed_genesis_hash=reconstructed_genesis_hash,
                    reconstructed_ledger_root=current_root_hash,
                    reconstructed_last_sequence_id=last_seq_id,
                    errors=[str(e)],
                )

            ckpt_valid, ckpt_errors = ckpt_provider.verify_checkpoint(
                checkpoint=checkpoint,
                reconstructed_genesis_hash=reconstructed_genesis_hash or "",
                reconstructed_root_hash=current_root_hash or "",
                reconstructed_last_sequence_id=last_seq_id,
                key_registry=registry,
            )

            if not ckpt_valid:
                status = LedgerVerificationStatus.ANCHOR_MISMATCH
                for err in ckpt_errors:
                    if "ANCHOR_KEY_MISMATCH" in err:
                        status = LedgerVerificationStatus.ANCHOR_KEY_MISMATCH
                        if external_trust_provider:
                            status = LedgerVerificationStatus.TRUST_ROOT_KEY_MISMATCH
                        break
                    elif "ANCHOR_SIGNATURE_INVALID" in err:
                        status = LedgerVerificationStatus.ANCHOR_SIGNATURE_INVALID
                        break
                    elif "ANCHOR_ROLLBACK_DETECTED" in err:
                        status = LedgerVerificationStatus.ANCHOR_ROLLBACK_DETECTED
                        break

                return LedgerVerificationResult(
                    status=status,
                    valid=False,
                    records_count=len(records),
                    reconstructed_genesis_hash=reconstructed_genesis_hash,
                    reconstructed_ledger_root=current_root_hash,
                    reconstructed_last_sequence_id=last_seq_id,
                    errors=ckpt_errors,
                )

        return LedgerVerificationResult(
            status=LedgerVerificationStatus.VALID,
            valid=True,
            records_count=len(records),
            reconstructed_genesis_hash=reconstructed_genesis_hash,
            reconstructed_ledger_root=current_root_hash,
            reconstructed_last_sequence_id=last_seq_id,
            errors=[],
        )
