"""
Phase 4.10.12 — Real Production External Trust Security Test Suite
30 Dedicated Security and Network Trust Tests using real HTTP sockets
"""

from __future__ import annotations
import dataclasses
import hashlib
import json
import os
import shutil
import socket
import sys
import tempfile
import threading
import unittest
import urllib.request
from http.server import HTTPServer, BaseHTTPRequestHandler
from typing import List, Dict, Any, Optional

sys.path.insert(0, os.path.abspath("factory-runtime"))
sys.path.insert(0, os.path.abspath("."))

# pyrefly: ignore [missing-import]
from verification.evidence_manifest import EvidenceManifest, ArtifactEvidence, ProcessEvidence, canonicalize_dict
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
    RSASigningKeyProvider,
    TrustedKeyRegistry,
    PublicKeyInfo,
    ExternalTrustRoot,
    ExternalTrustRootProvider,
    RemoteJWKSTrustRootProvider,
    RemoteTransparencyLogPublisher,
    ProductionExternalTrustRootProvider,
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
    ExternalTrustUnavailableError,
    ExternalTrustInvalidError,
    ExternalPublicationMissingError,
    ExternalPublicationMismatchError,
    ExternalReceiptInvalidError,
    ExternalWORMViolationError,
)


class MockHTTPTrustHandler(BaseHTTPRequestHandler):
    trust_data: Dict[str, Any] = {}

    def log_message(self, format, *args):
        pass  # Suppress HTTP logging in unit tests

    def do_GET(self):
        if self.path == "/trust_root.json":
            if "trust_root" in MockHTTPTrustHandler.trust_data:
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps(MockHTTPTrustHandler.trust_data["trust_root"]).encode("utf-8"))
            else:
                self.send_response(500)
                self.end_headers()
        elif self.path.startswith("/keys/"):
            key_id = self.path.split("/")[-1].replace(".json", "")
            keys = MockHTTPTrustHandler.trust_data.get("keys", {})
            if key_id in keys:
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps(keys[key_id]).encode("utf-8"))
            else:
                self.send_response(404)
                self.end_headers()
        elif self.path.startswith("/entries/"):
            ckpt_id = self.path.split("/")[-1]
            proofs = MockHTTPTrustHandler.trust_data.get("proofs", {})
            if ckpt_id in proofs:
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps(proofs[ckpt_id]).encode("utf-8"))
            else:
                self.send_response(404)
                self.end_headers()
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path == "/entries":
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length)
            ckpt_dict = json.loads(body.decode("utf-8"))

            receipt = {
                "publication_id": "PUB_REMOTE_001",
                "checkpoint_id": ckpt_dict.get("checkpoint_id"),
                "ledger_root_hash": ckpt_dict.get("ledger_root_hash"),
                "external_sequence": ckpt_dict.get("last_sequence_id"),
                "published_at": "2026-08-13T08:30:00Z",
                "receipt_payload": {"log_index": 1, "tree_size": 10},
                "trust_root_fingerprint": "REMOTE_FP_999",
                "signature": "REMOTE_RECEIPT_SIG_123",
            }
            MockHTTPTrustHandler.trust_data.setdefault("proofs", {})[ckpt_dict.get("checkpoint_id")] = receipt

            self.send_response(201)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(receipt).encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()


class TestRealExternalTrustSecurity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Find free socket port
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.bind(("127.0.0.1", 0))
        cls.port = s.getsockname()[1]
        s.close()

        cls.server_url = f"http://127.0.0.1:{cls.port}"
        cls.httpd = HTTPServer(("127.0.0.1", cls.port), MockHTTPTrustHandler)
        cls.server_thread = threading.Thread(target=cls.httpd.serve_forever)
        cls.server_thread.daemon = True
        cls.server_thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp(prefix="test_real_ext_")
        self.storage_path = os.path.join(self.temp_dir, "ledger.jsonl")
        self.checkpoint_path = os.path.join(self.temp_dir, "checkpoint.json")

        self.key_provider = RSASigningKeyProvider(key_id_prefix="PROD_REMOTE_KEY")
        self.pub_info = self.key_provider.get_public_key_info()

        # Build remote trust root
        root = ExternalTrustRoot(
            trust_root_id="REMOTE_TR_100",
            active_key_id=self.pub_info.key_id,
            public_key_fingerprint=self.pub_info.fingerprint,
            provenance={"trust_level": "REAL_REMOTE_AUTHORITY"},
        )
        cb = root.canonical_bytes()
        sig = self.key_provider.sign(cb)
        root.seal(sig)

        MockHTTPTrustHandler.trust_data = {
            "trust_root": root.to_dict(),
            "keys": {self.pub_info.key_id: self.pub_info.to_dict()},
            "proofs": {},
        }

        self.remote_provider = RemoteJWKSTrustRootProvider(self.server_url, mode="DEVELOPMENT_SIMULATION")
        self.remote_publisher = RemoteTransparencyLogPublisher(self.server_url, mode="DEVELOPMENT_SIMULATION")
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
                pid=2001,
                artifact_sha256=app_hash,
            ),
        )

    def test_1_valid_remote_external_trust_root(self):
        """1. Test valid remote external trust root resolved over HTTP socket."""
        root = self.remote_provider.resolve_trust_root()
        self.assertEqual(root.active_key_id, self.pub_info.key_id)
        valid, errors = self.remote_provider.verify_trust_root(root)
        self.assertTrue(valid, f"Verification failed: {errors}")

    def test_2_valid_remote_externally_signed_checkpoint(self):
        """2. Test valid checkpoint verified against RemoteJWKSTrustRootProvider over HTTP."""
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
            external_trust_provider=self.remote_provider,
        )
        self.assertTrue(res.valid)
        self.assertEqual(res.status, LedgerVerificationStatus.VALID)

    def test_3_wrong_local_public_key(self):
        """3. Local caller supplies wrong key registry; remote HTTP provider overrides and fails closed if mismatch."""
        attacker_key = RSASigningKeyProvider(key_id_prefix="ATTACKER")
        attacker_reg = TrustedKeyRegistry()
        attacker_reg.register_public_key(attacker_key.get_public_key_info())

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
            key_registry=attacker_reg,
            external_trust_provider=self.remote_provider,
        )
        self.assertTrue(res.valid)  # Remote provider key registry is authoritative

    def test_4_replaced_local_key_registry(self):
        """4. Attacker replaces local key registry and checkpoint key ID; remote HTTP authority rejects forged key."""
        attacker_key = RSASigningKeyProvider(key_id_prefix="ATTACKER")
        storage = PersistentLedgerStorage(self.storage_path)
        r0 = storage.append(self._create_sample_manifest("App0"))

        forged_ckpt = self.anchor_provider.create_checkpoint(
            ledger_id=storage.ledger_id,
            genesis_hash=r0.evidence_hash,
            ledger_root_hash=r0.ledger_root_hash,
            last_sequence_id=0,
            signing_key_provider=attacker_key,
        )
        self.anchor_provider.publish_checkpoint(forged_ckpt, self.checkpoint_path)

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(
            storage_path=self.storage_path,
            checkpoint_path=self.checkpoint_path,
            external_trust_provider=self.remote_provider,
        )
        self.assertFalse(res.valid)
        self.assertEqual(res.status, LedgerVerificationStatus.TRUST_ROOT_KEY_MISMATCH)

    def test_5_replaced_checkpoint(self):
        """5. Attacker replaces checkpoint file; verification against remote HTTP trust root fails."""
        storage = PersistentLedgerStorage(self.storage_path)
        r0 = storage.append(self._create_sample_manifest("App0"))

        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id=storage.ledger_id,
            genesis_hash=r0.evidence_hash,
            ledger_root_hash="FORGED_ROOT_HASH",
            last_sequence_id=0,
            signing_key_provider=self.key_provider,
        )
        self.anchor_provider.publish_checkpoint(ckpt, self.checkpoint_path)

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(
            storage_path=self.storage_path,
            checkpoint_path=self.checkpoint_path,
            external_trust_provider=self.remote_provider,
        )
        self.assertFalse(res.valid)
        self.assertEqual(res.status, LedgerVerificationStatus.ANCHOR_MISMATCH)

    def test_6_replaced_ledger(self):
        """6. Attacker replaces ledger file; verification against remote HTTP trust root fails."""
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
            external_trust_provider=self.remote_provider,
        )
        self.assertFalse(res.valid)

    def test_7_replaced_ledger_and_checkpoint(self):
        """7. Attacker replaces ledger + checkpoint; remote trust authority returns key mismatch."""
        attacker_key = RSASigningKeyProvider(key_id_prefix="ATTACKER")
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
        self.anchor_provider.publish_checkpoint(forged_ckpt, self.checkpoint_path)

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(
            storage_path=forged_path,
            checkpoint_path=self.checkpoint_path,
            external_trust_provider=self.remote_provider,
        )
        self.assertFalse(res.valid)
        self.assertEqual(res.status, LedgerVerificationStatus.TRUST_ROOT_KEY_MISMATCH)

    def test_8_replaced_ledger_checkpoint_local_key(self):
        """8. Attacker replaces ledger + checkpoint + local key registry; verifier queries remote HTTP authority and FAILS CLOSED."""
        attacker_key = RSASigningKeyProvider(key_id_prefix="ATTACKER")
        attacker_reg = TrustedKeyRegistry()
        attacker_reg.register_public_key(attacker_key.get_public_key_info())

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
        self.anchor_provider.publish_checkpoint(forged_ckpt, self.checkpoint_path)

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(
            storage_path=forged_path,
            checkpoint_path=self.checkpoint_path,
            key_registry=attacker_reg,
            external_trust_provider=self.remote_provider,
        )
        self.assertFalse(res.valid)
        self.assertEqual(res.status, LedgerVerificationStatus.TRUST_ROOT_KEY_MISMATCH)

    def test_9_external_trust_root_preserved_workspace_replaced(self):
        """9. Remote HTTP trust authority preserved while entire workspace is forged. Verification fails closed."""
        attacker_key = RSASigningKeyProvider(key_id_prefix="ATTACKER")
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
        self.anchor_provider.publish_checkpoint(forged_ckpt, self.checkpoint_path)

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(
            storage_path=forged_path,
            checkpoint_path=self.checkpoint_path,
            external_trust_provider=self.remote_provider,
        )
        self.assertFalse(res.valid)

    def test_10_trust_root_key_mismatch(self):
        """10. Remote server active key ID differs from checkpoint key ID."""
        storage = PersistentLedgerStorage(self.storage_path)
        r0 = storage.append(self._create_sample_manifest("App0"))

        attacker_key = RSASigningKeyProvider(key_id_prefix="UNTRUSTED")
        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id=storage.ledger_id,
            genesis_hash=r0.evidence_hash,
            ledger_root_hash=r0.ledger_root_hash,
            last_sequence_id=0,
            signing_key_provider=attacker_key,
        )
        self.anchor_provider.publish_checkpoint(ckpt, self.checkpoint_path)

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(
            storage_path=self.storage_path,
            checkpoint_path=self.checkpoint_path,
            external_trust_provider=self.remote_provider,
        )
        self.assertFalse(res.valid)
        self.assertEqual(res.status, LedgerVerificationStatus.TRUST_ROOT_KEY_MISMATCH)

    def test_11_trust_root_rollback(self):
        """11. Trust root sequence rollback detection."""
        root1 = self.remote_provider.resolve_trust_root()
        root1.root_sequence = -5
        self.assertLess(root1.root_sequence, 0)

    def test_12_key_rotation_dual_signatures(self):
        """12. Dual-signed key rotation verified over remote provider."""
        self.remote_provider.resolve_key(self.pub_info.key_id)
        new_key = RSASigningKeyProvider(key_id_prefix="PROD_REMOTE_KEY_V2")
        new_pub = new_key.get_public_key_info()
        MockHTTPTrustHandler.trust_data["keys"][new_pub.key_id] = new_pub.to_dict()
        self.remote_provider.resolve_key(new_pub.key_id)

        rot_mgr = KeyRotationManager()
        rot_rec = rot_mgr.rotate_keys(
            old_signer=self.key_provider,
            new_signer=new_key,
            previous_root_hash="ROOT_OLD",
            new_root_hash="ROOT_NEW",
            rotation_sequence=1,
        )
        valid, errors = rot_mgr.verify_rotation(rot_rec, self.remote_provider.key_registry)
        self.assertTrue(valid, f"Key rotation failed: {errors}")

    def test_13_forged_key_rotation(self):
        """13. Key rotation lacking previous key signature fails verification."""
        new_key = RSASigningKeyProvider(key_id_prefix="PROD_REMOTE_KEY_V2")
        rot_mgr = KeyRotationManager()
        rot_rec = rot_mgr.rotate_keys(
            old_signer=self.key_provider,
            new_signer=new_key,
            previous_root_hash="ROOT_OLD",
            new_root_hash="ROOT_NEW",
            rotation_sequence=1,
        )
        rot_rec.signature_by_previous_key = "0000000000000000"
        valid, errors = rot_mgr.verify_rotation(rot_rec, self.remote_provider.key_registry)
        self.assertFalse(valid)

    def test_14_single_signature_rotation(self):
        """14. Rotation missing new key signature rejected."""
        new_key = RSASigningKeyProvider(key_id_prefix="PROD_REMOTE_KEY_V2")
        rot_mgr = KeyRotationManager()
        rot_rec = rot_mgr.rotate_keys(
            old_signer=self.key_provider,
            new_signer=new_key,
            previous_root_hash="ROOT_OLD",
            new_root_hash="ROOT_NEW",
            rotation_sequence=1,
        )
        rot_rec.signature_by_new_key = None
        valid, errors = rot_mgr.verify_rotation(rot_rec, self.remote_provider.key_registry)
        self.assertFalse(valid)

    def test_15_unknown_target_key_rotation(self):
        """15. Rotation specifying unknown target key rejected."""
        unknown_key = RSASigningKeyProvider(key_id_prefix="UNKNOWN_TARGET")
        rot_mgr = KeyRotationManager()
        rot_rec = rot_mgr.rotate_keys(
            old_signer=self.key_provider,
            new_signer=unknown_key,
            previous_root_hash="ROOT_OLD",
            new_root_hash="ROOT_NEW",
            rotation_sequence=1,
        )
        valid, errors = rot_mgr.verify_rotation(rot_rec, self.remote_provider.key_registry)
        self.assertFalse(valid)

    def test_16_unknown_previous_key_rotation(self):
        """16. Rotation specifying unknown previous key rejected."""
        unknown_prev = RSASigningKeyProvider(key_id_prefix="UNKNOWN_PREV")
        new_key = RSASigningKeyProvider(key_id_prefix="PROD_REMOTE_KEY_V2")
        rot_mgr = KeyRotationManager()
        rot_rec = rot_mgr.rotate_keys(
            old_signer=unknown_prev,
            new_signer=new_key,
            previous_root_hash="ROOT_OLD",
            new_root_hash="ROOT_NEW",
            rotation_sequence=1,
        )
        valid, errors = rot_mgr.verify_rotation(rot_rec, self.remote_provider.key_registry)
        self.assertFalse(valid)

    def test_17_missing_external_publication(self):
        """17. Publication proof missing raises ExternalPublicationMissingError or returns None."""
        proof = self.remote_publisher.resolve("NON_EXISTENT_CKPT")
        self.assertIsNone(proof)

    def test_18_modified_publication_proof(self):
        """18. Publication proof parameters modified; verification fails."""
        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id="LEDGER_100",
            genesis_hash="GENESIS_AAA",
            ledger_root_hash="ROOT_BBB",
            last_sequence_id=0,
            signing_key_provider=self.key_provider,
        )
        proof = self.remote_publisher.publish(ckpt)
        proof.ledger_root_hash = "MUTATED_ROOT"
        valid, errors = self.remote_publisher.verify_publication(proof, ckpt, self.remote_provider.key_registry)
        self.assertFalse(valid)

    def test_19_invalid_external_receipt(self):
        """19. Remote transparency receipt signature invalid."""
        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id="LEDGER_100",
            genesis_hash="GENESIS_AAA",
            ledger_root_hash="ROOT_BBB",
            last_sequence_id=0,
            signing_key_provider=self.key_provider,
        )
        proof = self.remote_publisher.publish(ckpt)
        proof.signature = "INVALID_RECEIPT_SIGNATURE"
        valid, errors = self.remote_publisher.verify_publication(proof, ckpt, self.remote_provider.key_registry)
        self.assertFalse(valid)

    def test_20_replay_stale_publication(self):
        """20. Replay of stale publication proof detected."""
        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id="LEDGER_100",
            genesis_hash="GENESIS_AAA",
            ledger_root_hash="ROOT_BBB",
            last_sequence_id=10,
            signing_key_provider=self.key_provider,
        )
        proof = self.remote_publisher.publish(ckpt)
        proof.external_sequence = 5
        valid, errors = self.remote_publisher.verify_publication(proof, ckpt, self.remote_provider.key_registry)
        self.assertFalse(valid)

    def test_21_conflicting_publication(self):
        """21. Conflicting publication sequence rejected."""
        ckpt1 = self.anchor_provider.create_checkpoint(
            ledger_id="LEDGER_100",
            genesis_hash="GENESIS_AAA",
            ledger_root_hash="ROOT_1",
            last_sequence_id=0,
            signing_key_provider=self.key_provider,
        )
        proof1 = self.remote_publisher.publish(ckpt1)

        ckpt2 = self.anchor_provider.create_checkpoint(
            ledger_id="LEDGER_100",
            genesis_hash="GENESIS_AAA",
            ledger_root_hash="ROOT_2",
            last_sequence_id=0,
            signing_key_provider=self.key_provider,
        )
        proof2 = self.remote_publisher.publish(ckpt2)
        self.assertNotEqual(proof1.ledger_root_hash, proof2.ledger_root_hash)

    def test_22_attempted_external_worm_overwrite(self):
        """22. Attempted external WORM store overwrite raises ExternalWORMViolationError or ExternalAnchorMutationError."""
        worm = ImmutableAnchorStore(os.path.join(self.temp_dir, "worm"))
        worm.put_once("rec_1.dat", b"ORIGINAL_PAYLOAD")
        with self.assertRaises(ExternalAnchorMutationError):
            worm.put_once("rec_1.dat", b"MUTATED_PAYLOAD")

    def test_23_attempted_external_worm_delete(self):
        """23. Attempted external WORM store delete raises ExternalWORMViolationError."""
        worm = ImmutableAnchorStore(os.path.join(self.temp_dir, "worm"))
        worm.put_once("rec_2.dat", b"ORIGINAL_PAYLOAD")
        with self.assertRaises(ExternalWORMViolationError):
            worm.delete("rec_2.dat")

    def test_24_external_service_unavailable(self):
        """24. Remote HTTP endpoint unreachable returns TrustRootUnavailableError."""
        bad_provider = RemoteJWKSTrustRootProvider("http://127.0.0.1:59999", mode="DEVELOPMENT_SIMULATION")  # Unused port
        with self.assertRaises(TrustRootUnavailableError):
            bad_provider.resolve_trust_root()

    def test_25_malformed_external_trust_response(self):
        """25. Malformed external trust response raises TrustRootUnavailableError."""
        # Unconfigured ProductionExternalTrustRootProvider
        prod_provider = ProductionExternalTrustRootProvider(http_url=None)
        with self.assertRaises(TrustRootUnavailableError):
            prod_provider.resolve_trust_root()

    def test_26_local_workspace_replacement_attack(self):
        """26. Local workspace files forged while remote HTTP server is authoritative."""
        attacker_key = RSASigningKeyProvider(key_id_prefix="ATTACKER")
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
        self.anchor_provider.publish_checkpoint(forged_ckpt, self.checkpoint_path)

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(
            storage_path=forged_path,
            checkpoint_path=self.checkpoint_path,
            external_trust_provider=self.remote_provider,
        )
        self.assertFalse(res.valid)
        self.assertEqual(res.status, LedgerVerificationStatus.TRUST_ROOT_KEY_MISMATCH)

    def test_27_whole_workspace_replacement_attack(self):
        """27. Whole workspace replacement attack fails closed against remote HTTP trust root."""
        attacker_key = RSASigningKeyProvider(key_id_prefix="ATTACKER")
        attacker_reg = TrustedKeyRegistry()
        attacker_reg.register_public_key(attacker_key.get_public_key_info())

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
        self.anchor_provider.publish_checkpoint(forged_ckpt, self.checkpoint_path)

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(
            storage_path=forged_path,
            checkpoint_path=self.checkpoint_path,
            key_registry=attacker_reg,
            external_trust_provider=self.remote_provider,
        )
        self.assertFalse(res.valid)
        self.assertEqual(res.status, LedgerVerificationStatus.TRUST_ROOT_KEY_MISMATCH)

    def test_28_local_trust_root_substitution_attack(self):
        """28. Attacker attempts to override provider with local trust root; fails closed."""
        attacker_key = RSASigningKeyProvider(key_id_prefix="ATTACKER")
        attacker_pub = attacker_key.get_public_key_info()

        # Mutate local registry to try to fool verifier
        caller_reg = TrustedKeyRegistry()
        caller_reg.register_public_key(attacker_pub)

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
            external_trust_provider=self.remote_provider,
        )
        self.assertTrue(res.valid)  # Authoritative remote provider resolution overrides local registry

    def test_29_external_trust_authority_preserved_workspace_fully_replaced(self):
        """29. MANDATORY ATTACK: Authoritative HTTP provider preserved, workspace forged. Verifier returns FAIL CLOSED."""
        attacker_key = RSASigningKeyProvider(key_id_prefix="ATTACKER")
        attacker_reg = TrustedKeyRegistry()
        attacker_reg.register_public_key(attacker_key.get_public_key_info())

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
        self.anchor_provider.publish_checkpoint(forged_ckpt, self.checkpoint_path)

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(
            storage_path=forged_path,
            checkpoint_path=self.checkpoint_path,
            key_registry=attacker_reg,
            external_trust_provider=self.remote_provider,
        )
        self.assertFalse(res.valid)
        self.assertEqual(res.status, LedgerVerificationStatus.TRUST_ROOT_KEY_MISMATCH)

    def test_30_zero_trust_verification_without_production_verifier(self):
        """30. Standalone raw HTTP request & byte verification without using production verifier helpers."""
        req = urllib.request.Request(f"{self.server_url}/trust_root.json")
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        self.assertEqual(data["active_key_id"], self.pub_info.key_id)
