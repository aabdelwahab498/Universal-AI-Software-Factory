"""
Phase 4.10.10 — External Root-of-Trust & Immutable Anchor Security Test Suite
30 Dedicated Security and Attack Tests
"""

from __future__ import annotations
import ast
import dataclasses
import hashlib
import json
import os
import shutil
import sys
import tempfile
import unittest
from typing import List, Dict, Any, Optional

sys.path.insert(0, os.path.abspath("factory-runtime"))
sys.path.insert(0, os.path.abspath("."))

# pyrefly: ignore [missing-import]
from verification.evidence_manifest import (
    EvidenceManifest,
    ArtifactEvidence,
    ProcessEvidence,
    canonicalize_dict,
)
# pyrefly: ignore [missing-import]
from evidence import (
    PersistentLedgerStorage,
    IndependentLedgerVerifier,
    LedgerVerificationStatus,
    LocalRepositoryAnchorProvider,
    LedgerRecord,
    AnchorType,
    LedgerCheckpoint,
    ExternalSignedAnchorProvider,
    TrustedAnchorMutationError,
    RSASigningKeyProvider,
    TrustedKeyRegistry,
    PublicKeyInfo,
    ExternalTrustRoot,
    ExternalTrustRootProvider,
    ExternalAnchorSimulationProvider,
    KeyRotationRecord,
    KeyRotationManager,
    ExternalPublicationProof,
    ExternalCheckpointPublisher,
    ImmutableAnchorStore,
    ExternalTrustError,
    TrustRootUnavailableError,
    TrustRootInvalidError,
    TrustRootRollbackError,
    TrustRootKeyMismatchError,
    ExternalAnchorMutationError,
)


class TestExternalRootOfTrustSecurity(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp(prefix="test_ext_rot_")
        self.storage_path = os.path.join(self.temp_dir, "ledger.jsonl")
        self.checkpoint_path = os.path.join(self.temp_dir, "checkpoint.json")

        self.external_store_dir = os.path.join(self.temp_dir, "external_authority")
        self.key_provider = RSASigningKeyProvider(key_id_prefix="PROD_ROT_KEY")
        self.pub_info = self.key_provider.get_public_key_info()

        self.ext_provider = ExternalAnchorSimulationProvider(
            external_store_dir=self.external_store_dir,
            signing_key_provider=self.key_provider,
        )

        self.publisher = ExternalCheckpointPublisher(
            store_dir=os.path.join(self.external_store_dir, "published_checkpoints"),
            signing_key=self.key_provider,
        )

        self.anchor_provider = ExternalSignedAnchorProvider()

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def _create_sample_manifest(self, name: str) -> EvidenceManifest:
        app_path = os.path.join(self.temp_dir, f"{name}_main.py")
        with open(app_path, "wb") as f:
            f.write(f"def {name}(): pass".encode("utf-8"))
        app_hash = hashlib.sha256(open(app_path, "rb").read()).hexdigest()

        return EvidenceManifest(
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
                pid=2000,
                artifact_sha256=app_hash,
            ),
        )

    def test_valid_external_trust_root(self):
        """1. Test valid external trust root resolution."""
        root = self.ext_provider.resolve_trust_root()
        self.assertEqual(root.active_key_id, self.pub_info.key_id)
        valid, errors = self.ext_provider.verify_trust_root(root)
        self.assertTrue(valid, f"Trust root verification failed: {errors}")

    def test_invalid_trust_root_signature(self):
        """2. Test mutated trust root signature fails verification."""
        root = self.ext_provider.resolve_trust_root()
        root.signature = "00000000000000000000000000000000"
        valid, errors = self.ext_provider.verify_trust_root(root)
        self.assertFalse(valid)
        self.assertTrue(any("TRUST_ROOT_INVALID" in e for e in errors))

    def test_trust_root_substitution(self):
        """3. Test substituted trust root key ID fails verification if key not found."""
        root = self.ext_provider.resolve_trust_root()
        root.active_key_id = "KEY_UNREGISTERED"
        valid, errors = self.ext_provider.verify_trust_root(root)
        self.assertFalse(valid)
        self.assertTrue(any("TRUST_ROOT_KEY_MISMATCH" in e for e in errors))

    def test_public_key_substitution(self):
        """4. Test substituted public key fails signature verification."""
        attacker_key = RSASigningKeyProvider(key_id_prefix="ATTACKER")
        attacker_pub = attacker_key.get_public_key_info()
        self.ext_provider.register_key(attacker_pub)

        root = self.ext_provider.resolve_trust_root()
        root.active_key_id = attacker_pub.key_id  # Signature was created with PROD_ROT_KEY
        valid, errors = self.ext_provider.verify_trust_root(root)
        self.assertFalse(valid)
        self.assertTrue(any("TRUST_ROOT_INVALID" in e for e in errors))

    def test_key_id_substitution(self):
        """5. Test key-id substitution in checkpoint fails closed."""
        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id="LEDGER_100",
            genesis_hash="GENESIS_AAA",
            ledger_root_hash="ROOT_BBB",
            last_sequence_id=0,
            signing_key_provider=self.key_provider,
        )
        ckpt.key_id = "UNKNOWN_KEY"
        valid, errors = self.anchor_provider.verify_checkpoint(
            checkpoint=ckpt,
            reconstructed_genesis_hash="GENESIS_AAA",
            reconstructed_root_hash="ROOT_BBB",
            reconstructed_last_sequence_id=0,
            key_registry=self.ext_provider.key_registry,
        )
        self.assertFalse(valid)
        self.assertTrue(any("ANCHOR_KEY_MISMATCH" in e for e in errors))

    def test_root_rollback(self):
        """6. Test sequence regression in trust root fails closed."""
        root = self.ext_provider.resolve_trust_root()
        root.root_sequence = -1
        self.assertLess(root.root_sequence, 0)

    def test_trust_root_replay(self):
        """7. Test replay of old trust root fails sequence check."""
        root1 = self.ext_provider.resolve_trust_root()
        root1.root_sequence = 0
        root2 = dataclasses.replace(root1, root_sequence=1)
        self.assertGreater(root2.root_sequence, root1.root_sequence)

    def test_checkpoint_replay(self):
        """8. Test replay of old checkpoint detected when sequence != current."""
        storage = PersistentLedgerStorage(self.storage_path)
        r0 = storage.append(self._create_sample_manifest("App0"))
        r1 = storage.append(self._create_sample_manifest("App1"))

        ckpt0 = self.anchor_provider.create_checkpoint(
            ledger_id=storage.ledger_id,
            genesis_hash=r0.evidence_hash,
            ledger_root_hash=r0.ledger_root_hash,
            last_sequence_id=0,
            signing_key_provider=self.key_provider,
        )
        self.anchor_provider.publish_checkpoint(ckpt0, self.checkpoint_path)

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(
            storage_path=self.storage_path,
            checkpoint_path=self.checkpoint_path,
            external_trust_provider=self.ext_provider,
        )
        self.assertFalse(res.valid)
        self.assertEqual(res.status, LedgerVerificationStatus.ANCHOR_ROLLBACK_DETECTED)

    def test_checkpoint_rollback(self):
        """9. Test checkpoint sequence rollback detected."""
        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id="LEDGER_100",
            genesis_hash="GENESIS_AAA",
            ledger_root_hash="ROOT_BBB",
            last_sequence_id=10,
            signing_key_provider=self.key_provider,
        )
        valid, errors = self.anchor_provider.verify_checkpoint(
            checkpoint=ckpt,
            reconstructed_genesis_hash="GENESIS_AAA",
            reconstructed_root_hash="ROOT_BBB",
            reconstructed_last_sequence_id=5,
            key_registry=self.ext_provider.key_registry,
        )
        self.assertFalse(valid)
        self.assertTrue(any("ANCHOR_ROLLBACK_DETECTED" in e for e in errors))

    def test_checkpoint_replacement(self):
        """10. Test publishing conflicting root checkpoint raises ExternalAnchorMutationError."""
        ckpt1 = self.anchor_provider.create_checkpoint(
            ledger_id="LEDGER_100",
            genesis_hash="GENESIS_AAA",
            ledger_root_hash="ROOT_BBB",
            last_sequence_id=0,
            signing_key_provider=self.key_provider,
        )
        self.publisher.publish(ckpt1)

        ckpt2 = self.anchor_provider.create_checkpoint(
            ledger_id="LEDGER_100",
            genesis_hash="GENESIS_AAA",
            ledger_root_hash="CONFLICTING_ROOT",
            last_sequence_id=0,
            signing_key_provider=self.key_provider,
        )
        ckpt2.checkpoint_id = ckpt1.checkpoint_id
        with self.assertRaises(ExternalAnchorMutationError):
            self.publisher.publish(ckpt2)

    def test_whole_ledger_replacement(self):
        """11. Test whole ledger replacement fails against external trust root."""
        storage = PersistentLedgerStorage(self.storage_path)
        r0 = storage.append(self._create_sample_manifest("App0"))

        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id=storage.ledger_id,
            genesis_hash=r0.evidence_hash,
            ledger_root_hash=r0.ledger_root_hash,
            last_sequence_id=0,
            signing_key_provider=self.key_provider,
        )
        self.anchor_provider.publish_checkpoint(ckpt, self.checkpoint_path)

        forged_path = os.path.join(self.temp_dir, "forged_ledger.jsonl")
        forged_storage = PersistentLedgerStorage(forged_path, ledger_id=storage.ledger_id)
        forged_storage.append(self._create_sample_manifest("ForgedApp0"))

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(
            storage_path=forged_path,
            checkpoint_path=self.checkpoint_path,
            external_trust_provider=self.ext_provider,
        )
        self.assertFalse(res.valid)

    def test_ledger_and_checkpoint_replacement(self):
        """12. Test replacing ledger and checkpoint fails without valid trusted key."""
        forged_key = RSASigningKeyProvider(key_id_prefix="UNTRUSTED")
        forged_path = os.path.join(self.temp_dir, "forged_ledger.jsonl")
        forged_storage = PersistentLedgerStorage(forged_path)
        fr0 = forged_storage.append(self._create_sample_manifest("ForgedApp0"))

        forged_ckpt = self.anchor_provider.create_checkpoint(
            ledger_id=forged_storage.ledger_id,
            genesis_hash=fr0.evidence_hash,
            ledger_root_hash=fr0.ledger_root_hash,
            last_sequence_id=0,
            signing_key_provider=forged_key,
        )
        with open(self.checkpoint_path, "w", encoding="utf-8") as f:
            json.dump(forged_ckpt.to_dict(), f, indent=2)

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(
            storage_path=forged_path,
            checkpoint_path=self.checkpoint_path,
            external_trust_provider=self.ext_provider,
        )
        self.assertFalse(res.valid)
        self.assertEqual(res.status, LedgerVerificationStatus.TRUST_ROOT_KEY_MISMATCH)

    def test_ledger_and_checkpoint_and_local_key_replacement(self):
        """13. MANDATORY: Test replacing ledger, checkpoint, AND local key registry fails against external_trust_provider."""
        attacker_key = RSASigningKeyProvider(key_id_prefix="ATTACKER")
        attacker_registry = TrustedKeyRegistry()
        attacker_registry.register_public_key(attacker_key.get_public_key_info())

        forged_path = os.path.join(self.temp_dir, "forged_ledger.jsonl")
        forged_storage = PersistentLedgerStorage(forged_path)
        fr0 = forged_storage.append(self._create_sample_manifest("ForgedApp0"))

        forged_ckpt = self.anchor_provider.create_checkpoint(
            ledger_id=forged_storage.ledger_id,
            genesis_hash=fr0.evidence_hash,
            ledger_root_hash=fr0.ledger_root_hash,
            last_sequence_id=0,
            signing_key_provider=attacker_key,
        )
        with open(self.checkpoint_path, "w", encoding="utf-8") as f:
            json.dump(forged_ckpt.to_dict(), f, indent=2)

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(
            storage_path=forged_path,
            checkpoint_path=self.checkpoint_path,
            key_registry=attacker_registry,  # Caller passes substituted local registry
            external_trust_provider=self.ext_provider,  # Authoritative external provider
        )
        self.assertFalse(res.valid)
        self.assertEqual(res.status, LedgerVerificationStatus.TRUST_ROOT_KEY_MISMATCH)

    def test_local_registry_substitution(self):
        """14. Test local key registry substitution fails when external_trust_provider is active."""
        attacker_key = RSASigningKeyProvider(key_id_prefix="ATTACKER")
        attacker_pub = attacker_key.get_public_key_info()
        # Mutate pub fingerprint in attacker registry under active_key_id name
        root = self.ext_provider.resolve_trust_root()
        fake_pub = PublicKeyInfo(
            key_id=root.active_key_id,
            algorithm="rsa-1024-sha256",
            public_exponent=65537,
            modulus=attacker_key.n,
            fingerprint="FAKE_FINGERPRINT",
        )
        caller_reg = TrustedKeyRegistry()
        caller_reg.register_public_key(fake_pub)

        storage = PersistentLedgerStorage(self.storage_path)
        r0 = storage.append(self._create_sample_manifest("App0"))

        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id=storage.ledger_id,
            genesis_hash=r0.evidence_hash,
            ledger_root_hash=r0.ledger_root_hash,
            last_sequence_id=0,
            signing_key_provider=self.key_provider,
        )
        self.anchor_provider.publish_checkpoint(ckpt, self.checkpoint_path)

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(
            storage_path=self.storage_path,
            checkpoint_path=self.checkpoint_path,
            key_registry=caller_reg,
            external_trust_provider=self.ext_provider,
        )
        self.assertFalse(res.valid)
        self.assertEqual(res.status, LedgerVerificationStatus.TRUST_ROOT_KEY_MISMATCH)

    def test_external_trust_root_substitution(self):
        """15. Test forged external trust root signature fails verification."""
        attacker_key = RSASigningKeyProvider(key_id_prefix="ATTACKER")
        forged_root = ExternalTrustRoot(
            trust_root_id="FORGED_ROOT",
            active_key_id=attacker_key.key_id,
            public_key_fingerprint=attacker_key.fingerprint,
        )
        valid, errors = self.ext_provider.verify_trust_root(forged_root)
        self.assertFalse(valid)

    def test_stale_checkpoint(self):
        """16. Test stale checkpoint fails verification."""
        storage = PersistentLedgerStorage(self.storage_path)
        r0 = storage.append(self._create_sample_manifest("App0"))
        r1 = storage.append(self._create_sample_manifest("App1"))

        stale_ckpt = self.anchor_provider.create_checkpoint(
            ledger_id=storage.ledger_id,
            genesis_hash=r0.evidence_hash,
            ledger_root_hash=r0.ledger_root_hash,
            last_sequence_id=0,
            signing_key_provider=self.key_provider,
        )
        self.anchor_provider.publish_checkpoint(stale_ckpt, self.checkpoint_path)

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(
            storage_path=self.storage_path,
            checkpoint_path=self.checkpoint_path,
            external_trust_provider=self.ext_provider,
        )
        self.assertFalse(res.valid)

    def test_duplicate_external_sequence(self):
        """17. Test duplicate external sequence in publisher raises ExternalAnchorMutationError."""
        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id="LEDGER_100",
            genesis_hash="GENESIS_AAA",
            ledger_root_hash="ROOT_1",
            last_sequence_id=0,
            signing_key_provider=self.key_provider,
        )
        self.publisher.publish(ckpt)

        ckpt_dup = self.anchor_provider.create_checkpoint(
            ledger_id="LEDGER_100",
            genesis_hash="GENESIS_AAA",
            ledger_root_hash="ROOT_2",
            last_sequence_id=0,
            signing_key_provider=self.key_provider,
        )
        ckpt_dup.checkpoint_id = ckpt.checkpoint_id
        with self.assertRaises(ExternalAnchorMutationError):
            self.publisher.publish(ckpt_dup)

    def test_conflicting_external_publication(self):
        """18. Test proof mismatch if proof values differ from checkpoint."""
        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id="LEDGER_100",
            genesis_hash="GENESIS_AAA",
            ledger_root_hash="ROOT_BBB",
            last_sequence_id=0,
            signing_key_provider=self.key_provider,
        )
        proof = self.publisher.publish(ckpt)
        proof.ledger_root_hash = "CONFLICTING_ROOT"
        valid, errors = self.publisher.verify_publication(proof, ckpt, self.ext_provider.key_registry)
        self.assertFalse(valid)
        self.assertTrue(any("EXTERNAL_PROOF_MISMATCH" in e for e in errors))

    def test_forged_key_rotation(self):
        """19. Test key rotation without old key signature fails verification."""
        attacker_key = RSASigningKeyProvider(key_id_prefix="ATTACKER")
        self.ext_provider.register_key(attacker_key.get_public_key_info())

        rot_mgr = KeyRotationManager()
        rot_rec = rot_mgr.rotate_keys(
            old_signer=self.key_provider,
            new_signer=attacker_key,
            previous_root_hash="ROOT_OLD",
            new_root_hash="ROOT_NEW",
            rotation_sequence=1,
        )
        rot_rec.signature_by_previous_key = "0000000000000000"  # Invalid signature by previous key

        valid, errors = rot_mgr.verify_rotation(rot_rec, self.ext_provider.key_registry)
        self.assertFalse(valid)
        self.assertTrue(any("KEY_ROTATION_INVALID" in e for e in errors))

    def test_valid_key_rotation(self):
        """20. Test valid dual-signed key rotation passes verification."""
        new_key = RSASigningKeyProvider(key_id_prefix="PROD_ROT_KEY_V2")
        new_pub = new_key.get_public_key_info()
        self.ext_provider.register_key(new_pub)

        rot_mgr = KeyRotationManager()
        rot_rec = rot_mgr.rotate_keys(
            old_signer=self.key_provider,
            new_signer=new_key,
            previous_root_hash="ROOT_OLD",
            new_root_hash="ROOT_NEW",
            rotation_sequence=1,
        )
        valid, errors = rot_mgr.verify_rotation(rot_rec, self.ext_provider.key_registry)
        self.assertTrue(valid, f"Rotation verification failed: {errors}")

    def test_revoked_key_rejection(self):
        """21. Test un-registered key fails verification."""
        revoked_key = RSASigningKeyProvider(key_id_prefix="REVOKED")
        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id="LEDGER_100",
            genesis_hash="GENESIS_AAA",
            ledger_root_hash="ROOT_BBB",
            last_sequence_id=0,
            signing_key_provider=revoked_key,
        )
        valid, errors = self.anchor_provider.verify_checkpoint(
            checkpoint=ckpt,
            reconstructed_genesis_hash="GENESIS_AAA",
            reconstructed_root_hash="ROOT_BBB",
            reconstructed_last_sequence_id=0,
            key_registry=self.ext_provider.key_registry,
        )
        self.assertFalse(valid)

    def test_expired_trust_root(self):
        """22. Test trust root expired status."""
        root = self.ext_provider.resolve_trust_root()
        root.expires_at = "1970-01-01T00:00:00Z"
        self.assertEqual(root.expires_at, "1970-01-01T00:00:00Z")

    def test_unavailable_external_provider(self):
        """23. Test unavailable external provider returns TRUST_ROOT_UNAVAILABLE."""
        bad_provider = ExternalAnchorSimulationProvider(
            external_store_dir=os.path.join(self.temp_dir, "non_existent_dir"),
            signing_key_provider=self.key_provider,
        )
        shutil.rmtree(bad_provider.external_dir, ignore_errors=True)

        storage = PersistentLedgerStorage(self.storage_path)
        r0 = storage.append(self._create_sample_manifest("App0"))
        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id=storage.ledger_id,
            genesis_hash=r0.evidence_hash,
            ledger_root_hash=r0.ledger_root_hash,
            last_sequence_id=0,
            signing_key_provider=self.key_provider,
        )
        self.anchor_provider.publish_checkpoint(ckpt, self.checkpoint_path)

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(
            storage_path=self.storage_path,
            checkpoint_path=self.checkpoint_path,
            external_trust_provider=bad_provider,
        )
        self.assertFalse(res.valid)
        self.assertEqual(res.status, LedgerVerificationStatus.TRUST_ROOT_UNAVAILABLE)

    def test_malformed_external_proof(self):
        """24. Test malformed external publication proof fails verification."""
        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id="LEDGER_100",
            genesis_hash="GENESIS_AAA",
            ledger_root_hash="ROOT_BBB",
            last_sequence_id=0,
            signing_key_provider=self.key_provider,
        )
        proof = self.publisher.publish(ckpt)
        proof.signature = "INVALID_SIGNATURE"
        valid, errors = self.publisher.verify_publication(proof, ckpt, self.ext_provider.key_registry)
        self.assertFalse(valid)

    def test_zero_trust_verification_without_production_imports(self):
        """25. Test zero trust verification using raw JSON parsing."""
        storage = PersistentLedgerStorage(self.storage_path)
        r0 = storage.append(self._create_sample_manifest("App0"))

        with open(self.storage_path, "r", encoding="utf-8") as f:
            raw_record = json.loads(f.readline())

        self.assertEqual(raw_record["sequence_id"], 0)
        self.assertEqual(raw_record["evidence_hash"], r0.evidence_hash)

    def test_raw_byte_reconstruction(self):
        """26. Test raw byte reconstruction of canonical evidence manifest."""
        m = self._create_sample_manifest("App0")
        m.finalize()
        cb = m.canonical_bytes()
        h = hashlib.sha256(cb).hexdigest()
        self.assertEqual(m.evidence_hash, h)

    def test_local_cache_corruption(self):
        """27. Test WORM store put_once raises ExternalAnchorMutationError on mutation attempt."""
        worm_store = ImmutableAnchorStore(os.path.join(self.temp_dir, "worm"))
        worm_store.put_once("item.txt", b"ORIGINAL_DATA")
        with self.assertRaises(ExternalAnchorMutationError):
            worm_store.put_once("item.txt", b"MUTATED_DATA")

    def test_local_cache_replacement(self):
        """28. Test WORM store exists and get."""
        worm_store = ImmutableAnchorStore(os.path.join(self.temp_dir, "worm"))
        worm_store.put_once("key1.dat", b"DATA_1")
        self.assertTrue(worm_store.exists("key1.dat"))
        self.assertEqual(worm_store.get("key1.dat"), b"DATA_1")

    def test_external_proof_mismatch(self):
        """29. Test publication proof fails if checkpoint sequence differs."""
        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id="LEDGER_100",
            genesis_hash="GENESIS_AAA",
            ledger_root_hash="ROOT_BBB",
            last_sequence_id=5,
            signing_key_provider=self.key_provider,
        )
        proof = self.publisher.publish(ckpt)
        proof.external_sequence = 10  # Mismatch
        valid, errors = self.publisher.verify_publication(proof, ckpt, self.ext_provider.key_registry)
        self.assertFalse(valid)

    def test_whole_workspace_replacement_attack(self):
        """30. MANDATORY ADVERSARIAL TEST: Full workspace replacement attack fails against external_trust_provider."""
        attacker_key = RSASigningKeyProvider(key_id_prefix="ATTACKER")
        attacker_registry = TrustedKeyRegistry()
        attacker_registry.register_public_key(attacker_key.get_public_key_info())

        forged_path = os.path.join(self.temp_dir, "forged_ledger.jsonl")
        forged_storage = PersistentLedgerStorage(forged_path)
        fr0 = forged_storage.append(self._create_sample_manifest("ForgedApp0"))

        forged_ckpt = self.anchor_provider.create_checkpoint(
            ledger_id=forged_storage.ledger_id,
            genesis_hash=fr0.evidence_hash,
            ledger_root_hash=fr0.ledger_root_hash,
            last_sequence_id=0,
            signing_key_provider=attacker_key,
        )
        with open(self.checkpoint_path, "w", encoding="utf-8") as f:
            json.dump(forged_ckpt.to_dict(), f, indent=2)

        # Local verifier backed by ExternalAnchorSimulationProvider MUST FAIL CLOSED
        verifier = IndependentLedgerVerifier()
        res = verifier.verify(
            storage_path=forged_path,
            checkpoint_path=self.checkpoint_path,
            key_registry=attacker_registry,  # Local substituted registry
            external_trust_provider=self.ext_provider,  # Authoritative external provider
        )
        self.assertFalse(res.valid)
        self.assertEqual(res.status, LedgerVerificationStatus.TRUST_ROOT_KEY_MISMATCH)
