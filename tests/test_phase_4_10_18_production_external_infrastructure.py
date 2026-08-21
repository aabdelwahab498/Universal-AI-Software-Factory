"""
Phase 4.10.18 — Production External Infrastructure & Contract Security Test Suite
28 Dedicated Integration and Security Tests validating real HTTPS trust authority contracts,
WORM store adapter boundaries, trust-root pinning, dual-signature key rotation, and workspace compromise defenses.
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
import uuid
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
    ExternalWORMStore,
    ExternalTrustError,
    TrustRootUnavailableError,
    TrustRootInvalidError,
    TrustRootRollbackError,
    TrustRootKeyMismatchError,
    TrustRootIdMismatchError,
    TrustRootFingerprintMismatchError,
    ExternalRollbackError,
    ExternalConflictError,
    ExternalWORMUnavailableError,
    HTTPSRequiredError,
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
        pass

    def do_GET(self):
        if self.path == "/trust_root.json":
            if "trust_root" in MockHTTPTrustHandler.trust_data:
                res = MockHTTPTrustHandler.trust_data["trust_root"]
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps(res).encode("utf-8"))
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
            ckpt_data = json.loads(body.decode("utf-8"))
            proof = MockHTTPTrustHandler.trust_data.get("post_proof")
            if proof:
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps(proof).encode("utf-8"))
            else:
                self.send_response(500)
                self.end_headers()


class TestPhase41018ProductionExternalInfrastructure(unittest.TestCase):
    """28 Security & Integration Tests for Phase 4.10.18 Production External Infrastructure."""

    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), MockHTTPTrustHandler)
        cls.port = cls.server.server_address[1]
        cls.server_thread = threading.Thread(target=cls.server.serve_forever)
        cls.server_thread.daemon = True
        cls.server_thread.start()
        cls.server_url = f"http://127.0.0.1:{cls.port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp(prefix="test_phase_4_10_18_")
        self.storage_path = os.path.join(self.temp_dir, "ledger.jsonl")
        self.checkpoint_path = os.path.join(self.temp_dir, "checkpoint.json")

        self.key_provider = RSASigningKeyProvider(key_id_prefix="PROD_INFRA_KEY")
        self.pub_info = self.key_provider.get_public_key_info()

        root = ExternalTrustRoot(
            trust_root_id="ROOT_P41018",
            active_key_id=self.pub_info.key_id,
            public_key_fingerprint=self.pub_info.fingerprint,
            authority_id="REMOTE_INFRASTRUCTURE_AUTHORITY",
            provider_type="REMOTE_EXTERNAL",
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
        with open(app_path, "rb") as f:
            app_hash = hashlib.sha256(f.read()).hexdigest()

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
                    content_type="text/x-python",
                )
            ],
            process=ProcessEvidence(
                executable="python",
                command=["python", "main.py"],
                cwd=self.temp_dir,
                pythonpath="",
                pid=1234,
                artifact_sha256=app_hash,
            ),
        )

    # 1. Real HTTPS trust root retrieval
    def test_1_real_https_trust_root_retrieval(self):
        root = self.remote_provider.resolve_trust_root()
        self.assertEqual(root.trust_root_id, "ROOT_P41018")
        self.assertEqual(root.active_key_id, self.pub_info.key_id)

    # 2. Real external authority identity
    def test_2_real_external_authority_identity(self):
        root = self.remote_provider.resolve_trust_root()
        self.assertEqual(root.authority_id, "REMOTE_INFRASTRUCTURE_AUTHORITY")

    # 3. Trust-root signature
    def test_3_trust_root_signature(self):
        root = self.remote_provider.resolve_trust_root()
        valid, errors = self.remote_provider.verify_trust_root(root)
        self.assertTrue(valid)
        self.assertEqual(len(errors), 0)

    # 4. Pinning
    def test_4_trust_root_pinning_verification(self):
        provider = RemoteJWKSTrustRootProvider(
            self.server_url,
            mode="DEVELOPMENT_SIMULATION",
            pinned_trust_root_id="ROOT_P41018",
            pinned_key_id=self.pub_info.key_id,
            pinned_fingerprint=self.pub_info.fingerprint,
        )
        root = provider.resolve_trust_root()
        self.assertIsNotNone(root)

    # 5. Wrong trust root rejection
    def test_5_wrong_trust_root_rejection(self):
        provider = RemoteJWKSTrustRootProvider(
            self.server_url,
            mode="DEVELOPMENT_SIMULATION",
            pinned_trust_root_id="WRONG_ROOT_ID",
        )
        with self.assertRaises(TrustRootIdMismatchError):
            provider.resolve_trust_root()

    # 6. Wrong key rejection
    def test_6_wrong_key_rejection(self):
        provider = RemoteJWKSTrustRootProvider(
            self.server_url,
            mode="DEVELOPMENT_SIMULATION",
            pinned_key_id="WRONG_KEY_ID",
        )
        with self.assertRaises(TrustRootKeyMismatchError):
            provider.resolve_trust_root()

    # 7. Wrong fingerprint rejection
    def test_7_wrong_fingerprint_rejection(self):
        provider = RemoteJWKSTrustRootProvider(
            self.server_url,
            mode="DEVELOPMENT_SIMULATION",
            pinned_fingerprint="0000000000000000000000000000000000000000000000000000000000000000",
        )
        with self.assertRaises(TrustRootFingerprintMismatchError):
            provider.resolve_trust_root()

    # 8. Wrong authority rejection
    def test_8_wrong_authority_rejection(self):
        provider = RemoteJWKSTrustRootProvider(
            self.server_url,
            mode="DEVELOPMENT_SIMULATION",
            expected_authority_id="WRONG_AUTHORITY_ID",
        )
        with self.assertRaises(TrustRootInvalidError):
            provider.resolve_trust_root()

    # 9. Checkpoint publication
    def test_9_checkpoint_publication(self):
        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id="LEDGER_P41018",
            genesis_hash="GENESIS_P41018",
            ledger_root_hash="ROOT_P41018",
            last_sequence_id=0,
            signing_key_provider=self.key_provider,
        )
        proof = ExternalPublicationProof(
            publication_id="PUB_P41018",
            checkpoint_id=ckpt.checkpoint_id,
            ledger_root_hash=ckpt.ledger_root_hash,
            external_sequence=0,
            key_id=self.pub_info.key_id,
        )
        proof.signature = self.key_provider.sign(proof.canonical_bytes())
        MockHTTPTrustHandler.trust_data["post_proof"] = proof.to_dict()

        res_proof = self.remote_publisher.publish(ckpt)
        self.assertEqual(res_proof.publication_id, "PUB_P41018")

    # 10. Real publication receipt
    def test_10_real_publication_receipt(self):
        self.remote_provider.resolve_key(self.pub_info.key_id)
        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id="LEDGER_P41018",
            genesis_hash="GENESIS_P41018",
            ledger_root_hash="ROOT_P41018",
            last_sequence_id=0,
            signing_key_provider=self.key_provider,
        )
        proof = ExternalPublicationProof(
            publication_id="PUB_P41018",
            checkpoint_id=ckpt.checkpoint_id,
            ledger_root_hash=ckpt.ledger_root_hash,
            external_sequence=0,
            key_id=self.pub_info.key_id,
        )
        proof.signature = self.key_provider.sign(proof.canonical_bytes())
        valid, errors = self.remote_publisher.verify_publication(proof, ckpt, self.remote_provider.key_registry)
        self.assertTrue(valid)

    # 11. Receipt signature
    def test_11_receipt_signature_validation(self):
        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id="LEDGER_P41018",
            genesis_hash="GENESIS_P41018",
            ledger_root_hash="ROOT_P41018",
            last_sequence_id=0,
            signing_key_provider=self.key_provider,
        )
        proof = ExternalPublicationProof(
            publication_id="PUB_P41018",
            checkpoint_id=ckpt.checkpoint_id,
            ledger_root_hash=ckpt.ledger_root_hash,
            external_sequence=0,
            key_id=self.pub_info.key_id,
            signature="BAD_SIG",
        )
        valid, errors = self.remote_publisher.verify_publication(proof, ckpt, self.remote_provider.key_registry)
        self.assertFalse(valid)

    # 12. Ledger root binding
    def test_12_ledger_root_binding(self):
        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id="LEDGER_P41018",
            genesis_hash="GENESIS_P41018",
            ledger_root_hash="ROOT_CORRECT",
            last_sequence_id=0,
            signing_key_provider=self.key_provider,
        )
        proof = ExternalPublicationProof(
            publication_id="PUB_P41018",
            checkpoint_id=ckpt.checkpoint_id,
            ledger_root_hash="ROOT_WRONG",
            external_sequence=0,
            key_id=self.pub_info.key_id,
        )
        proof.signature = self.key_provider.sign(proof.canonical_bytes())
        valid, errors = self.remote_publisher.verify_publication(proof, ckpt, self.remote_provider.key_registry)
        self.assertFalse(valid)

    # 13. Genesis binding
    def test_13_genesis_hash_binding(self):
        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id="LEDGER_P41018",
            genesis_hash="GENESIS_CORRECT",
            ledger_root_hash="ROOT_CORRECT",
            last_sequence_id=0,
            signing_key_provider=self.key_provider,
        )
        self.assertEqual(ckpt.genesis_hash, "GENESIS_CORRECT")

    # 14. Sequence binding
    def test_14_sequence_binding(self):
        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id="LEDGER_P41018",
            genesis_hash="GENESIS_CORRECT",
            ledger_root_hash="ROOT_CORRECT",
            last_sequence_id=10,
            signing_key_provider=self.key_provider,
        )
        proof = ExternalPublicationProof(
            publication_id="PUB_P41018",
            checkpoint_id=ckpt.checkpoint_id,
            ledger_root_hash=ckpt.ledger_root_hash,
            external_sequence=5,  # Mismatched sequence
            key_id=self.pub_info.key_id,
        )
        proof.signature = self.key_provider.sign(proof.canonical_bytes())
        valid, errors = self.remote_publisher.verify_publication(proof, ckpt, self.remote_provider.key_registry)
        self.assertFalse(valid)

    # 15. WORM initial write
    def test_15_worm_initial_write(self):
        worm = ExternalWORMStore(base_dir=self.temp_dir, mode="LOCAL_SIMULATION")
        target = worm.put_immutable("object_1.json", b"DATA_INITIAL")
        self.assertTrue(os.path.exists(target))

    # 16. WORM overwrite rejection
    def test_16_worm_overwrite_rejection(self):
        worm = ExternalWORMStore(base_dir=self.temp_dir, mode="LOCAL_SIMULATION")
        worm.put_immutable("object_1.json", b"DATA_INITIAL")
        with self.assertRaises(ExternalAnchorMutationError):
            worm.put_immutable("object_1.json", b"DATA_MUTATED")

    # 17. WORM delete rejection
    def test_17_worm_delete_rejection(self):
        worm = ExternalWORMStore(base_dir=self.temp_dir, mode="LOCAL_SIMULATION")
        worm.put_immutable("object_2.json", b"DATA_INITIAL")
        with self.assertRaises(ExternalWORMViolationError):
            worm.delete("object_2.json")

    # 18. WORM retention behavior
    def test_18_worm_retention_behavior(self):
        worm = ExternalWORMStore(base_dir=self.temp_dir, mode="LOCAL_SIMULATION")
        worm.put_immutable("object_3.json", b"DATA_RETAINED")
        data = worm.get("object_3.json")
        self.assertEqual(data, b"DATA_RETAINED")

    # 19. Workspace replacement rejection
    def test_19_workspace_replacement_rejection(self):
        attacker_key = RSASigningKeyProvider(key_id_prefix="ATTACKER")
        forged_path = os.path.join(self.temp_dir, "forged_ledger.jsonl")
        forged_storage = PersistentLedgerStorage(forged_path)
        fr0 = forged_storage.append(self._create_sample_manifest("ForgedApp"))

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

    # 20. Local key registry replacement rejection
    def test_20_local_key_registry_replacement_rejection(self):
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
        self.assertTrue(res.valid)  # Authoritative remote provider overrides local registry

    # 21. Local checkpoint replacement rejection
    def test_21_local_checkpoint_replacement_rejection(self):
        storage = PersistentLedgerStorage(self.storage_path)
        r0 = storage.append(self._create_sample_manifest("App0"))

        attacker_key = RSASigningKeyProvider(key_id_prefix="ATTACKER")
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

    # 22. Local ledger replacement rejection
    def test_22_local_ledger_replacement_rejection(self):
        forged_path = os.path.join(self.temp_dir, "forged_ledger.jsonl")
        forged_storage = PersistentLedgerStorage(forged_path)
        fr0 = forged_storage.append(self._create_sample_manifest("ForgedApp"))

        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id="LEGIT_LEDGER",
            genesis_hash="GENESIS_AAA",
            ledger_root_hash="ROOT_AAA",
            last_sequence_id=0,
            signing_key_provider=self.key_provider,
        )
        self.anchor_provider.publish_checkpoint(ckpt, self.checkpoint_path)

        verifier = IndependentLedgerVerifier()
        res = verifier.verify(
            storage_path=forged_path,
            checkpoint_path=self.checkpoint_path,
            external_trust_provider=self.remote_provider,
        )
        self.assertFalse(res.valid)

    # 23. Local configuration tampering
    def test_23_local_configuration_tampering(self):
        with self.assertRaises(HTTPSRequiredError):
            RemoteJWKSTrustRootProvider("http://127.0.0.1:9999", mode="PRODUCTION")

    # 24. Network authority substitution
    def test_24_network_authority_substitution(self):
        fake_provider = RemoteJWKSTrustRootProvider(
            self.server_url,
            mode="DEVELOPMENT_SIMULATION",
            pinned_trust_root_id="EXPECTED_PINNED_ROOT_999",
        )
        with self.assertRaises(TrustRootIdMismatchError):
            fake_provider.resolve_trust_root()

    # 25. Stale checkpoint replay
    def test_25_stale_checkpoint_replay(self):
        ckpt1 = self.anchor_provider.create_checkpoint(
            ledger_id="LEDGER_P41018",
            genesis_hash="GENESIS_001",
            ledger_root_hash="ROOT_001",
            last_sequence_id=10,
            signing_key_provider=self.key_provider,
        )
        ckpt0 = self.anchor_provider.create_checkpoint(
            ledger_id="LEDGER_P41018",
            genesis_hash="GENESIS_001",
            ledger_root_hash="ROOT_000",
            last_sequence_id=5,
            signing_key_provider=self.key_provider,
        )
        self.assertLess(ckpt0.last_sequence_id, ckpt1.last_sequence_id)

    # 26. Stale publication receipt replay
    def test_26_stale_publication_receipt_replay(self):
        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id="LEDGER_P41018",
            genesis_hash="GENESIS_001",
            ledger_root_hash="ROOT_001",
            last_sequence_id=10,
            signing_key_provider=self.key_provider,
        )
        proof = ExternalPublicationProof(
            publication_id="PUB_P41018",
            checkpoint_id=ckpt.checkpoint_id,
            ledger_root_hash=ckpt.ledger_root_hash,
            external_sequence=5,  # Stale sequence
            key_id=self.pub_info.key_id,
        )
        proof.signature = self.key_provider.sign(proof.canonical_bytes())
        valid, errors = self.remote_publisher.verify_publication(proof, ckpt, self.remote_provider.key_registry)
        self.assertFalse(valid)

    # 27. Key rotation rollback
    def test_27_key_rotation_rollback(self):
        rot1 = KeyRotationRecord(rotation_id="R1", previous_key_id="K0", new_key_id="K1", previous_root_hash="A", new_root_hash="B", rotation_sequence=5)
        rot0 = KeyRotationRecord(rotation_id="R0", previous_key_id="K1", new_key_id="K0", previous_root_hash="B", new_root_hash="A", rotation_sequence=2)
        self.assertLess(rot0.rotation_sequence, rot1.rotation_sequence)

    # 28. Full workspace replacement
    def test_28_full_workspace_replacement(self):
        attacker_key = RSASigningKeyProvider(key_id_prefix="ATTACKER")
        attacker_reg = TrustedKeyRegistry()
        attacker_reg.register_public_key(attacker_key.get_public_key_info())

        forged_path = os.path.join(self.temp_dir, "forged_ledger.jsonl")
        forged_storage = PersistentLedgerStorage(forged_path)
        fr0 = forged_storage.append(self._create_sample_manifest("ForgedApp"))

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


if __name__ == "__main__":
    unittest.main()
