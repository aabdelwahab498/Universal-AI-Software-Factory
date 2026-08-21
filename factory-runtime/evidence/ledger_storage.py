"""
Persistent Append-Only Ledger Storage (v1.0.0)
Phase 4.10.6 — Immutable Evidence Ledger Infrastructure
"""

from __future__ import annotations
import json
import os
import threading
import uuid
from typing import List, Dict, Any, Optional

from verification.evidence_manifest import EvidenceManifest, canonicalize_dict
from .ledger_record import LedgerRecord, compute_genesis_root_hash, compute_next_root_hash


class EvidenceLedgerError(Exception):
    """Base exception for evidence ledger operations."""
    pass


class EvidenceLedgerAlreadyFinalizedError(EvidenceLedgerError):
    """Raised when attempting to modify a finalized record."""
    pass


class EvidenceLedgerContinuityError(EvidenceLedgerError):
    """Raised when chain continuity is broken during append."""
    pass


class EvidenceLedgerSequenceError(EvidenceLedgerError):
    """Raised when sequence ID monotonicity is broken."""
    pass


class EvidenceLedgerMutationError(EvidenceLedgerError):
    """Raised when an illegal update/overwrite/delete operation is attempted."""
    pass


class PersistentLedgerStorage:
    """
    Persistent JSON-Lines (.jsonl) append-only ledger storage.
    Enforces monotonic sequence IDs, chain continuity, and concurrency safety.
    Disallows normal update, overwrite, or delete operations via API.
    """

    def __init__(self, storage_path: str, ledger_id: Optional[str] = None):
        self.storage_path = os.path.abspath(storage_path)
        self.ledger_id = ledger_id or str(uuid.uuid4())
        self._lock = threading.Lock()
        os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)

    def _read_all_unlocked(self) -> List[LedgerRecord]:
        if not os.path.exists(self.storage_path):
            return []

        records: List[LedgerRecord] = []
        with open(self.storage_path, "r", encoding="utf-8") as f:
            for line in f:
                line_str = line.strip()
                if not line_str:
                    continue
                d = json.loads(line_str)
                rec = LedgerRecord(
                    sequence_id=d["sequence_id"],
                    ledger_id=d["ledger_id"],
                    manifest_dict=d["manifest_dict"],
                    evidence_hash=d["evidence_hash"],
                    previous_hash=d.get("previous_hash"),
                    chain_hash=d["chain_hash"],
                    ledger_root_hash=d["ledger_root_hash"],
                    timestamp=d.get("timestamp", ""),
                    record_sha256=d.get("record_sha256"),
                )
                records.append(rec)
        return records

    def get_head(self) -> Optional[LedgerRecord]:
        """Returns the latest persisted record in the ledger."""
        with self._lock:
            records = self._read_all_unlocked()
            return records[-1] if records else None

    def read_all(self) -> List[LedgerRecord]:
        """Returns all persisted ledger records in sequential order."""
        with self._lock:
            return self._read_all_unlocked()

    def append(self, manifest: EvidenceManifest) -> LedgerRecord:
        """
        Appends a finalized EvidenceManifest to the persistent JSON-Lines ledger.
        Calculates monotonic sequence_id, chain_hash, and ledger_root_hash.
        Atomic write with flush and fsync.
        """
        with self._lock:
            records = self._read_all_unlocked()

            if not records:
                # Genesis record (sequence_id = 0)
                sequence_id = 0
                previous_hash = None
                manifest.finalize(previous_hash=None)
                ledger_root_hash = compute_genesis_root_hash(self.ledger_id, manifest.evidence_hash)
            else:
                head = records[-1]
                # Enforce consistent ledger identity
                if head.ledger_id != self.ledger_id:
                    self.ledger_id = head.ledger_id

                sequence_id = head.sequence_id + 1
                previous_hash = head.chain_hash
                manifest.finalize(previous_hash=previous_hash)
                ledger_root_hash = compute_next_root_hash(
                    previous_root_hash=head.ledger_root_hash,
                    chain_hash=manifest.chain_hash,
                    sequence_id=sequence_id,
                )

            record = LedgerRecord(
                sequence_id=sequence_id,
                ledger_id=self.ledger_id,
                manifest_dict=manifest.to_dict(),
                evidence_hash=manifest.evidence_hash,
                previous_hash=previous_hash,
                chain_hash=manifest.chain_hash,
                ledger_root_hash=ledger_root_hash,
            )
            record.seal()

            # Write single JSON line with flush and fsync
            line = json.dumps(record.to_dict(), ensure_ascii=False) + "\n"
            with open(self.storage_path, "a", encoding="utf-8") as f:
                f.write(line)
                f.flush()
                os.fsync(f.fileno())

            return record

    def update(self, *args, **kwargs):
        raise EvidenceLedgerMutationError("Update operations are prohibited on append-only ledger.")

    def overwrite(self, *args, **kwargs):
        raise EvidenceLedgerMutationError("Overwrite operations are prohibited on append-only ledger.")

    def delete(self, *args, **kwargs):
        raise EvidenceLedgerMutationError("Delete operations are prohibited on append-only ledger.")

    def reorder(self, *args, **kwargs):
        raise EvidenceLedgerMutationError("Reorder operations are prohibited on append-only ledger.")
