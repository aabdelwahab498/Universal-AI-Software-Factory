"""
Phase 4.10.6 — Dedicated Evidence Ledger Security & Adversarial Test Suite
"""

from __future__ import annotations
import ast
import hashlib
import json
import os
import shutil
import sys
import tempfile
import threading
import time
import unittest
from typing import List, Dict, Any, Optional

# pyrefly: ignore [missing-import]
from verification.evidence_manifest import (
    EvidenceManifest,
    ArtifactEvidence,
    ProcessEvidence,
    NetworkEvidence,
    HttpEvidence,
    canonicalize_dict,
)
# pyrefly: ignore [missing-import]
from evidence import (
    PersistentLedgerStorage,
    IndependentLedgerVerifier,
    LedgerVerificationStatus,
    LocalRepositoryAnchorProvider,
    LedgerRecord,
    EvidenceLedgerMutationError,
)


class TestEvidenceLedgerSecurity(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp(prefix="test_ledger_sec_")
        self.storage_path = os.path.join(self.temp_dir, "ledger.jsonl")
        self.anchor_path = os.path.join(self.temp_dir, "anchor.json")

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def _create_sample_manifest(self, name: str) -> EvidenceManifest:
        app_path = os.path.join(self.temp_dir, f"{name}_main.py")
        with open(app_path, "wb") as f:
            f.write(f"def {name}(): pass".encode("utf-8"))
        app_hash = hashlib.sha256(open(app_path, "rb").read()).hexdigest()

        manifest = EvidenceManifest(
            project_name=name,
            output_dir=self.temp_dir,
            artifacts=[
                ArtifactEvidence(
                    logical_name="app/main.py",
                    relative_path="app/main.py",
                    absolute_path=app_path,
                    size_bytes=os.path.getsize(app_path),
                    sha256=app_hash,
                    content_type="PYTHON",
                )
            ],
            process=ProcessEvidence(
                executable=sys.executable,
                command=["python"],
                cwd=self.temp_dir,
                pythonpath=self.temp_dir,
                pid=1000,
                artifact_sha256=app_hash,
            ),
            network=NetworkEvidence(
                host="127.0.0.1", port=8080, listening=True, owning_pid=1000, ownership_proven=True
            ),
            http=HttpEvidence(
                method="GET",
                url="http://127.0.0.1:8080/health",
                status_code=200,
                content_type="application/json",
                response_sha256="abc",
                response_identity=name,
            ),
        )
        return manifest

    def test_append_first_record(self):
        """1. Test appending genesis record (sequence_id = 0, previous_hash = None)."""
        storage = PersistentLedgerStorage(self.storage_path)
        m1 = self._create_sample_manifest("AppOne")
        rec0 = storage.append(m1)

        self.assertEqual(rec0.sequence_id, 0)
        self.assertIsNone(rec0.previous_hash)
        self.assertIsNotNone(rec0.chain_hash)
        self.assertIsNotNone(rec0.ledger_root_hash)

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(self.storage_path)
        self.assertTrue(res.valid)
        self.assertEqual(res.records_count, 1)

    def test_append_second_record(self):
        """2. Test appending second record (sequence_id = 1, previous_hash = rec0.chain_hash)."""
        storage = PersistentLedgerStorage(self.storage_path)
        rec0 = storage.append(self._create_sample_manifest("AppOne"))
        rec1 = storage.append(self._create_sample_manifest("AppTwo"))

        self.assertEqual(rec1.sequence_id, 1)
        self.assertEqual(rec1.previous_hash, rec0.chain_hash)
        self.assertNotEqual(rec1.ledger_root_hash, rec0.ledger_root_hash)

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(self.storage_path)
        self.assertTrue(res.valid)
        self.assertEqual(res.records_count, 2)

    def test_sequence_monotonicity(self):
        """3. Test sequence IDs advance strictly 0, 1, 2..."""
        storage = PersistentLedgerStorage(self.storage_path)
        for i in range(5):
            rec = storage.append(self._create_sample_manifest(f"App_{i}"))
            self.assertEqual(rec.sequence_id, i)

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(self.storage_path)
        self.assertTrue(res.valid)
        self.assertEqual(res.records_count, 5)

    def test_previous_hash_continuity(self):
        """4. Test current.previous_hash == previous.chain_hash across records."""
        storage = PersistentLedgerStorage(self.storage_path)
        r0 = storage.append(self._create_sample_manifest("A"))
        r1 = storage.append(self._create_sample_manifest("B"))
        r2 = storage.append(self._create_sample_manifest("C"))

        self.assertEqual(r1.previous_hash, r0.chain_hash)
        self.assertEqual(r2.previous_hash, r1.chain_hash)

    def test_duplicate_sequence_rejected(self):
        """5. Test duplicate sequence IDs in storage cause sequence gap error."""
        storage = PersistentLedgerStorage(self.storage_path)
        r0 = storage.append(self._create_sample_manifest("A"))

        # Duplicate line in .jsonl file
        with open(self.storage_path, "r", encoding="utf-8") as f:
            line = f.read().strip()
        with open(self.storage_path, "a", encoding="utf-8") as f:
            f.write(line + "\n")

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(self.storage_path)
        self.assertFalse(res.valid)
        self.assertEqual(res.status, LedgerVerificationStatus.SEQUENCE_GAP_DETECTED)

    def test_overwrite_rejected(self):
        """6. Test update/overwrite/delete operations raise EvidenceLedgerMutationError."""
        storage = PersistentLedgerStorage(self.storage_path)
        storage.append(self._create_sample_manifest("A"))

        with self.assertRaises(EvidenceLedgerMutationError):
            storage.update()

        with self.assertRaises(EvidenceLedgerMutationError):
            storage.overwrite()

        with self.assertRaises(EvidenceLedgerMutationError):
            storage.delete()

    def test_delete_record_detected(self):
        """7. Test deleting a record from storage file causes verifier to detect sequence gap/discontinuity."""
        storage = PersistentLedgerStorage(self.storage_path)
        r0 = storage.append(self._create_sample_manifest("A"))
        r1 = storage.append(self._create_sample_manifest("B"))
        r2 = storage.append(self._create_sample_manifest("C"))

        # Delete middle line (r1)
        with open(self.storage_path, "r", encoding="utf-8") as f:
            lines = [l for l in f.readlines() if l.strip()]

        with open(self.storage_path, "w", encoding="utf-8") as f:
            f.write(lines[0] + lines[2])

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(self.storage_path)
        self.assertFalse(res.valid)
        self.assertIn(res.status, [LedgerVerificationStatus.SEQUENCE_GAP_DETECTED, LedgerVerificationStatus.CHAIN_DISCONTINUITY])

    def test_reorder_detected(self):
        """8. Test swapping two records causes chain discontinuity / sequence gap error."""
        storage = PersistentLedgerStorage(self.storage_path)
        storage.append(self._create_sample_manifest("A"))
        storage.append(self._create_sample_manifest("B"))

        with open(self.storage_path, "r", encoding="utf-8") as f:
            lines = [l for l in f.readlines() if l.strip()]

        with open(self.storage_path, "w", encoding="utf-8") as f:
            f.write(lines[1] + lines[0])

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(self.storage_path)
        self.assertFalse(res.valid)

    def test_insert_record_detected(self):
        """9. Test inserting a fake record into the middle of the storage file fails verification."""
        storage = PersistentLedgerStorage(self.storage_path)
        storage.append(self._create_sample_manifest("A"))
        storage.append(self._create_sample_manifest("B"))

        fake_manifest = self._create_sample_manifest("Fake")
        fake_manifest.finalize(previous_hash="fake_prev")

        fake_rec = {
            "sequence_id": 1,
            "ledger_id": storage.ledger_id,
            "manifest_dict": fake_manifest.to_dict(),
            "evidence_hash": fake_manifest.evidence_hash,
            "previous_hash": "fake_prev",
            "chain_hash": fake_manifest.chain_hash,
            "ledger_root_hash": "fake_root",
            "timestamp": "2026-08-13T00:00:00Z",
            "record_sha256": "fake_sha",
        }

        with open(self.storage_path, "r", encoding="utf-8") as f:
            lines = [l for l in f.readlines() if l.strip()]

        with open(self.storage_path, "w", encoding="utf-8") as f:
            f.write(lines[0] + json.dumps(fake_rec) + "\n" + lines[1])

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(self.storage_path)
        self.assertFalse(res.valid)

    def test_modified_record_detected(self):
        """10. Test modifying 1 field in stored JSON record causes TAMPERED_RECORD failure."""
        storage = PersistentLedgerStorage(self.storage_path)
        storage.append(self._create_sample_manifest("A"))

        with open(self.storage_path, "r", encoding="utf-8") as f:
            d = json.loads(f.read().strip())

        d["manifest_dict"]["project_name"] = "TamperedAppName"

        with open(self.storage_path, "w", encoding="utf-8") as f:
            f.write(json.dumps(d) + "\n")

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(self.storage_path)
        self.assertFalse(res.valid)
        self.assertEqual(res.status, LedgerVerificationStatus.TAMPERED_RECORD)

    def test_modified_chain_hash_detected(self):
        """11. Test modifying stored chain_hash causes CHAIN_DISCONTINUITY or TAMPERED_RECORD."""
        storage = PersistentLedgerStorage(self.storage_path)
        storage.append(self._create_sample_manifest("A"))

        with open(self.storage_path, "r", encoding="utf-8") as f:
            d = json.loads(f.read().strip())

        d["chain_hash"] = "0000000000000000000000000000000000000000000000000000000000000000"

        with open(self.storage_path, "w", encoding="utf-8") as f:
            f.write(json.dumps(d) + "\n")

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(self.storage_path)
        self.assertFalse(res.valid)

    def test_modified_genesis_detected(self):
        """12. Test modifying sequence_id 0 genesis breaks entire downstream verification."""
        storage = PersistentLedgerStorage(self.storage_path)
        storage.append(self._create_sample_manifest("A"))
        storage.append(self._create_sample_manifest("B"))

        with open(self.storage_path, "r", encoding="utf-8") as f:
            lines = [json.loads(l.strip()) for l in f if l.strip()]

        lines[0]["evidence_hash"] = "1111111111111111111111111111111111111111111111111111111111111111"

        with open(self.storage_path, "w", encoding="utf-8") as f:
            for l in lines:
                f.write(json.dumps(l) + "\n")

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(self.storage_path)
        self.assertFalse(res.valid)

    def test_missing_anchor_detected(self):
        """13. Test verifier returns ANCHOR_MISSING if specified anchor file does not exist."""
        storage = PersistentLedgerStorage(self.storage_path)
        storage.append(self._create_sample_manifest("A"))

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(self.storage_path, anchor_path=os.path.join(self.temp_dir, "non_existent.json"))
        self.assertFalse(res.valid)
        self.assertEqual(res.status, LedgerVerificationStatus.ANCHOR_MISSING)

    def test_wrong_anchor_detected(self):
        """14. Test verifier returns ANCHOR_MISMATCH if anchor root hash does not match ledger."""
        storage = PersistentLedgerStorage(self.storage_path)
        r0 = storage.append(self._create_sample_manifest("A"))

        provider = LocalRepositoryAnchorProvider()
        anchor = provider.create_anchor(
            ledger_id=storage.ledger_id,
            genesis_hash=r0.evidence_hash,
            ledger_root_hash="WRONG_ROOT_HASH",
            last_sequence_id=0,
        )
        provider.save_anchor(anchor, self.anchor_path)

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(self.storage_path, anchor_path=self.anchor_path)
        self.assertFalse(res.valid)
        self.assertEqual(res.status, LedgerVerificationStatus.ANCHOR_MISMATCH)

    def test_fork_detected(self):
        """15. Test verifier detects competing records branching from same sequence_id/previous_hash."""
        storage = PersistentLedgerStorage(self.storage_path)
        r0 = storage.append(self._create_sample_manifest("A"))
        r1 = storage.append(self._create_sample_manifest("B"))

        # Create fork record competing with r1 for sequence_id = 1
        fork_manifest = self._create_sample_manifest("ForkB")
        fork_manifest.finalize(previous_hash=r0.chain_hash)
        fork_rec = LedgerRecord(
            sequence_id=1,
            ledger_id=storage.ledger_id,
            manifest_dict=fork_manifest.to_dict(),
            evidence_hash=fork_manifest.evidence_hash,
            previous_hash=r0.chain_hash,
            chain_hash=fork_manifest.chain_hash,
            ledger_root_hash="fork_root",
        )
        fork_rec.seal()

        with open(self.storage_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(fork_rec.to_dict()) + "\n")

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(self.storage_path)
        self.assertFalse(res.valid)
        self.assertEqual(res.status, LedgerVerificationStatus.FORK_DETECTED)

    def test_ledger_root_reconstruction(self):
        """16. Test verifier independently recomputes ledger_root_hash matching stored value."""
        storage = PersistentLedgerStorage(self.storage_path)
        r0 = storage.append(self._create_sample_manifest("A"))
        r1 = storage.append(self._create_sample_manifest("B"))

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(self.storage_path)
        self.assertTrue(res.valid)
        self.assertEqual(res.reconstructed_ledger_root, r1.ledger_root_hash)

    def test_independent_reconstruction(self):
        """17. Test IndependentLedgerVerifier operates from disk without in-memory state."""
        storage = PersistentLedgerStorage(self.storage_path)
        r0 = storage.append(self._create_sample_manifest("A"))
        r1 = storage.append(self._create_sample_manifest("B"))

        provider = LocalRepositoryAnchorProvider()
        anchor = provider.create_anchor(
            ledger_id=storage.ledger_id,
            genesis_hash=r0.evidence_hash,
            ledger_root_hash=r1.ledger_root_hash,
            last_sequence_id=1,
        )
        provider.save_anchor(anchor, self.anchor_path)

        # Fresh verifier instance
        verifier = IndependentLedgerVerifier()
        res = verifier.verify(self.storage_path, anchor_path=self.anchor_path)

        self.assertTrue(res.valid)
        self.assertEqual(res.status, LedgerVerificationStatus.VALID)
        self.assertEqual(res.records_count, 2)
        self.assertEqual(res.reconstructed_genesis_hash, r0.evidence_hash)
        self.assertEqual(res.reconstructed_ledger_root, r1.ledger_root_hash)

    def test_malformed_record_detected(self):
        """18. Test non-JSON string line causes MALFORMED_RECORD."""
        with open(self.storage_path, "w", encoding="utf-8") as f:
            f.write("CORRUPT NON JSON LINE\n")

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(self.storage_path)
        self.assertFalse(res.valid)
        self.assertEqual(res.status, LedgerVerificationStatus.MALFORMED_RECORD)

    def test_truncated_record_detected(self):
        """19. Test partial JSON line causes MALFORMED_RECORD."""
        with open(self.storage_path, "w", encoding="utf-8") as f:
            f.write('{"sequence_id": 0, "ledger_id": "abc"\n')

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(self.storage_path)
        self.assertFalse(res.valid)
        self.assertEqual(res.status, LedgerVerificationStatus.MALFORMED_RECORD)

    def test_concurrent_append_protection(self):
        """20. Test multi-threaded concurrent appends without sequence corruption."""
        storage = PersistentLedgerStorage(self.storage_path)
        threads: List[threading.Thread] = []

        def worker(idx: int):
            m = self._create_sample_manifest(f"ThreadApp_{idx}")
            storage.append(m)

        for i in range(10):
            t = threading.Thread(target=worker, args=(i,))
            threads.append(t)
            t.start()

        for t in threads:
            t.join()

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(self.storage_path)
        self.assertTrue(res.valid, f"Concurrent verification failed: {res.errors}")
        self.assertEqual(res.records_count, 10)

    def test_crash_safe_append_behavior(self):
        """21. Test data is flushed and readable immediately after append."""
        storage = PersistentLedgerStorage(self.storage_path)
        r0 = storage.append(self._create_sample_manifest("AppCrashTest"))

        self.assertTrue(os.path.exists(self.storage_path))
        self.assertGreater(os.path.getsize(self.storage_path), 0)

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(self.storage_path)
        self.assertTrue(res.valid)

    def test_zero_trust_status_field_verification(self):
        """22. Test verifier ignores fake status fields in stored JSON."""
        storage = PersistentLedgerStorage(self.storage_path)
        storage.append(self._create_sample_manifest("A"))

        with open(self.storage_path, "r", encoding="utf-8") as f:
            d = json.loads(f.read().strip())

        d["manifest_dict"]["verification_status"] = "FAKE_VALID"
        d["manifest_dict"]["project_name"] = "MODIFIED_PROJECT_NAME"

        with open(self.storage_path, "w", encoding="utf-8") as f:
            f.write(json.dumps(d) + "\n")

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(self.storage_path)
        self.assertFalse(res.valid)

    def test_whole_ledger_rewrite_test(self):
        """23. MANDATORY: Test adversary rewriting entire ledger R0'...Rn' with new hashes."""
        storage = PersistentLedgerStorage(self.storage_path)
        r0 = storage.append(self._create_sample_manifest("A"))
        r1 = storage.append(self._create_sample_manifest("B"))

        provider = LocalRepositoryAnchorProvider()
        anchor = provider.create_anchor(
            ledger_id=storage.ledger_id,
            genesis_hash=r0.evidence_hash,
            ledger_root_hash=r1.ledger_root_hash,
            last_sequence_id=1,
        )
        provider.save_anchor(anchor, self.anchor_path)

        # Adversary creates forged ledger R0'...R1'
        forged_path = os.path.join(self.temp_dir, "forged_ledger.jsonl")
        forged_storage = PersistentLedgerStorage(forged_path, ledger_id=storage.ledger_id)
        forged_storage.append(self._create_sample_manifest("ForgedA"))
        forged_storage.append(self._create_sample_manifest("ForgedB"))

        # Verification against original anchor MUST FAIL
        verifier = IndependentLedgerVerifier()
        res = verifier.verify(forged_path, anchor_path=self.anchor_path)

        self.assertFalse(res.valid)
        self.assertEqual(res.status, LedgerVerificationStatus.ANCHOR_MISMATCH)

    def test_anchor_replacement_test(self):
        """24. MANDATORY: Test adversary replacing both ledger and local anchor file."""
        storage = PersistentLedgerStorage(self.storage_path)
        r0 = storage.append(self._create_sample_manifest("A"))

        provider = LocalRepositoryAnchorProvider()
        anchor = provider.create_anchor(
            ledger_id=storage.ledger_id,
            genesis_hash=r0.evidence_hash,
            ledger_root_hash=r0.ledger_root_hash,
            last_sequence_id=0,
        )
        provider.save_anchor(anchor, self.anchor_path)

        # Adversary replaces both ledger and anchor file locally
        os.remove(self.storage_path)
        os.remove(self.anchor_path)

        forged_storage = PersistentLedgerStorage(self.storage_path)
        forged_r0 = forged_storage.append(self._create_sample_manifest("ForgedApp"))

        forged_anchor = provider.create_anchor(
            ledger_id=forged_storage.ledger_id,
            genesis_hash=forged_r0.evidence_hash,
            ledger_root_hash=forged_r0.ledger_root_hash,
            last_sequence_id=0,
        )
        provider.save_anchor(forged_anchor, self.anchor_path)

        # Verification passes locally, but metadata explicitly marks trust_level="LOCAL_REPOSITORY"
        verifier = IndependentLedgerVerifier()
        res = verifier.verify(self.storage_path, anchor_path=self.anchor_path)
        self.assertTrue(res.valid)

        loaded_anchor = provider.load_anchor(self.anchor_path)
        self.assertEqual(loaded_anchor.provenance_metadata.get("trust_level"), "LOCAL_REPOSITORY")
        self.assertEqual(loaded_anchor.provenance_metadata.get("external_immutability"), "NOT_PROVEN")

    def test_ast_verification_boundary(self):
        """Phase 3B Boundary: Prove generative factories do NOT import evidence ledger code."""
        factories = [
            "factory_python/python_generator.py",
            "factory_database/database_generator.py",
            "factory-runtime/orchestration/master_factory.py",
        ]
        forbidden = ["evidence", "ledger", "PersistentLedgerStorage", "IndependentLedgerVerifier"]

        for rel_path in factories:
            full_path = os.path.join("c:\\Users\\USER\\Universal-AI-Software-Factory", rel_path)
            if not os.path.exists(full_path):
                continue

            with open(full_path, "r", encoding="utf-8") as f:
                tree = ast.parse(f.read(), filename=full_path)

            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        for fb in forbidden:
                            self.assertNotIn(
                                fb, alias.name, f"Factory file '{rel_path}' illegally imports '{alias.name}'"
                            )
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        for fb in forbidden:
                            self.assertNotIn(
                                fb, node.module, f"Factory file '{rel_path}' illegally imports from '{node.module}'"
                            )
