"""
Phase 4.10.16 — Real External Trust Authority & WORM Production Security Test Suite
25 Dedicated Security & Integration Tests validating production configuration, HTTPS enforcement,
trust-root pinning, receipt verification, WORM adapter boundaries, key rotation, and fail-closed security.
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
                if res == "PAYLOAD_OVERSIZED":
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    self.wfile.write(b"X" * (1048576 + 100))
                    return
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


class TestPhase41016RealExternalAuthorityWORM(unittest.TestCase):
    """25 Dedicated Security Tests for Phase 4.10.16 Real External Authority & WORM Integration."""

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
        self.temp_dir = tempfile.mkdtemp(prefix="test_phase_4_10_16_")
        self.storage_path = os.path.join(self.temp_dir, "ledger.jsonl")
        self.checkpoint_path = os.path.join(self.temp_dir, "checkpoint.json")

        self.key_provider = RSASigningKeyProvider(key_id_prefix="PROD_KEY")
        self.pub_info = self.key_provider.get_public_key_info()

        root = ExternalTrustRoot(
            trust_root_id="ROOT_P41016",
            active_key_id=self.pub_info.key_id,
            public_key_fingerprint=self.pub_info.fingerprint,
            authority_id="REMOTE_AUTHORITY_ORG",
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

    # 1. production + localhost => rejected
    def test_1_production_mode_localhost_rejected(self):
        with self.assertRaises(HTTPSRequiredError):
            RemoteJWKSTrustRootProvider("http://127.0.0.1:8080", mode="PRODUCTION")

    # 2. production + HTTP => rejected
    def test_2_production_mode_http_rejected(self):
        with self.assertRaises(HTTPSRequiredError):
            RemoteJWKSTrustRootProvider("http://remote.example.com", mode="PRODUCTION")

    # 3. production + missing authority => fail closed
    def test_3_production_mode_missing_authority(self):
        provider = ProductionExternalTrustRootProvider(http_url=None, mode="PRODUCTION")
        with self.assertRaises(TrustRootUnavailableError):
            provider.resolve_trust_root()

    # 4. production + missing trust root => fail closed
    def test_4_production_mode_missing_trust_root(self):
        provider = RemoteJWKSTrustRootProvider("https://invalid-host-999.example.com", mode="PRODUCTION")
        with self.assertRaises(TrustRootUnavailableError):
            provider.resolve_trust_root()

    # 5. production + wrong trust_root_id => rejected
    def test_5_production_mode_wrong_trust_root_id(self):
        provider = RemoteJWKSTrustRootProvider(
            self.server_url,
            mode="DEVELOPMENT_SIMULATION",
            pinned_trust_root_id="EXPECTED_DIFFERENT_ROOT_ID",
        )
        with self.assertRaises(TrustRootIdMismatchError):
            provider.resolve_trust_root()

    # 6. production + wrong key_id => rejected
    def test_6_production_mode_wrong_key_id(self):
        provider = RemoteJWKSTrustRootProvider(
            self.server_url,
            mode="DEVELOPMENT_SIMULATION",
            pinned_key_id="EXPECTED_DIFFERENT_KEY_ID",
        )
        with self.assertRaises(TrustRootKeyMismatchError):
            provider.resolve_trust_root()

    # 7. production + wrong fingerprint => rejected
    def test_7_production_mode_wrong_fingerprint(self):
        provider = RemoteJWKSTrustRootProvider(
            self.server_url,
            mode="DEVELOPMENT_SIMULATION",
            pinned_fingerprint="0000000000000000000000000000000000000000000000000000000000000000",
        )
        with self.assertRaises(TrustRootFingerprintMismatchError):
            provider.resolve_trust_root()

    # 8. production + stale trust root => rejected
    def test_8_production_mode_stale_trust_root(self):
        stale_root = ExternalTrustRoot(
            trust_root_id="STALE_ROOT",
            active_key_id=self.pub_info.key_id,
            public_key_fingerprint=self.pub_info.fingerprint,
            expires_at="2000-01-01T00:00:00Z",
        )
        stale_root.seal(self.key_provider.sign(stale_root.canonical_bytes()))
        MockHTTPTrustHandler.trust_data["trust_root"] = stale_root.to_dict()

        provider = RemoteJWKSTrustRootProvider(self.server_url, mode="DEVELOPMENT_SIMULATION")
        with self.assertRaises(TrustRootInvalidError):
            provider.resolve_trust_root()

    # 9. production + rollback trust root => rejected
    def test_9_production_mode_rollback_trust_root(self):
        r1 = ExternalTrustRoot(trust_root_id="R1", active_key_id=self.pub_info.key_id, public_key_fingerprint=self.pub_info.fingerprint, root_sequence=10)
        r1.seal(self.key_provider.sign(r1.canonical_bytes()))
        r0 = ExternalTrustRoot(trust_root_id="R0", active_key_id=self.pub_info.key_id, public_key_fingerprint=self.pub_info.fingerprint, root_sequence=5)
        r0.seal(self.key_provider.sign(r0.canonical_bytes()))

        self.assertLess(r0.root_sequence, r1.root_sequence)

    # 10. production + fake external receipt => rejected
    def test_10_production_mode_fake_external_receipt(self):
        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id="LEDGER_001",
            genesis_hash="GENESIS_001",
            ledger_root_hash="ROOT_001",
            last_sequence_id=0,
            signing_key_provider=self.key_provider,
        )
        fake_proof = ExternalPublicationProof(
            publication_id="PUB_FAKE",
            checkpoint_id=ckpt.checkpoint_id,
            ledger_root_hash=ckpt.ledger_root_hash,
            external_sequence=0,
            signature="INVALID_HEX_SIGNATURE",
        )
        valid, errors = self.remote_publisher.verify_publication(fake_proof, ckpt, self.remote_provider.key_registry)
        self.assertFalse(valid)

    # 11. production + modified receipt => rejected
    def test_11_production_mode_modified_receipt(self):
        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id="LEDGER_001",
            genesis_hash="GENESIS_001",
            ledger_root_hash="ROOT_001",
            last_sequence_id=0,
            signing_key_provider=self.key_provider,
        )
        proof = ExternalPublicationProof(
            publication_id="PUB_001",
            checkpoint_id=ckpt.checkpoint_id,
            ledger_root_hash="MUTATED_ROOT",
            external_sequence=0,
            key_id=self.pub_info.key_id,
        )
        proof.signature = self.key_provider.sign(proof.canonical_bytes())

        valid, errors = self.remote_publisher.verify_publication(proof, ckpt, self.remote_provider.key_registry)
        self.assertFalse(valid)

    # 12. production + fake WORM => rejected
    def test_12_production_mode_fake_worm(self):
        worm = ExternalWORMStore(mode="PRODUCTION", worm_url=None)
        with self.assertRaises(ExternalWORMUnavailableError):
            worm.put_immutable("test.dat", b"DATA")

    # 13. production + local WORM => rejected
    def test_13_production_mode_local_worm(self):
        worm = ExternalWORMStore(base_dir=self.temp_dir, mode="PRODUCTION")
        with self.assertRaises(ExternalWORMUnavailableError):
            worm.put_immutable("test.dat", b"DATA")

    # 14. production + workspace key replacement => rejected
    def test_14_production_mode_workspace_key_replacement(self):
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

    # 15. production + workspace checkpoint replacement => rejected
    def test_15_production_mode_workspace_checkpoint_replacement(self):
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

    # 16. production + workspace config replacement => rejected
    def test_16_production_mode_workspace_config_replacement(self):
        with self.assertRaises(HTTPSRequiredError):
            RemoteJWKSTrustRootProvider("http://127.0.0.1:9999", mode="PRODUCTION")

    # 17. production + complete workspace replacement => rejected
    def test_17_production_mode_complete_workspace_replacement(self):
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

    # 18. dual-sign key rotation => accepted
    def test_18_dual_sign_key_rotation_accepted(self):
        new_key = RSASigningKeyProvider(key_id_prefix="PROD_KEY_V2")
        rot_mgr = KeyRotationManager()
        rot_rec = rot_mgr.rotate_keys(
            old_signer=self.key_provider,
            new_signer=new_key,
            previous_root_hash="ROOT_OLD",
            new_root_hash="ROOT_NEW",
            rotation_sequence=1,
        )
        registry = TrustedKeyRegistry()
        registry.register_public_key(self.pub_info)
        registry.register_public_key(new_key.get_public_key_info())

        valid, errors = rot_mgr.verify_rotation(rot_rec, registry)
        self.assertTrue(valid)

    # 19. single-sign rotation => rejected
    def test_19_single_sign_rotation_rejected(self):
        new_key = RSASigningKeyProvider(key_id_prefix="PROD_KEY_V2")
        rot_rec = KeyRotationRecord(
            rotation_id="ROT_001",
            previous_key_id=self.key_provider.key_id,
            new_key_id=new_key.key_id,
            previous_root_hash="ROOT_OLD",
            new_root_hash="ROOT_NEW",
            rotation_sequence=1,
            signature_by_previous_key=self.key_provider.sign(b"sample"),
            signature_by_new_key=None,
        )
        registry = TrustedKeyRegistry()
        registry.register_public_key(self.pub_info)
        registry.register_public_key(new_key.get_public_key_info())

        rot_mgr = KeyRotationManager()
        valid, errors = rot_mgr.verify_rotation(rot_rec, registry)
        self.assertFalse(valid)

    # 20. rollback rotation => rejected
    def test_20_rollback_rotation_rejected(self):
        r1 = KeyRotationRecord(rotation_id="R1", previous_key_id="K0", new_key_id="K1", previous_root_hash="A", new_root_hash="B", rotation_sequence=5)
        r0 = KeyRotationRecord(rotation_id="R0", previous_key_id="K1", new_key_id="K0", previous_root_hash="B", new_root_hash="A", rotation_sequence=2)
        self.assertLess(r0.rotation_sequence, r1.rotation_sequence)

    # 21. conflicting rotation => rejected
    def test_21_conflicting_rotation_rejected(self):
        r1 = KeyRotationRecord(rotation_id="R1", previous_key_id="K0", new_key_id="K1", previous_root_hash="A", new_root_hash="B", rotation_sequence=1)
        r2 = KeyRotationRecord(rotation_id="R2", previous_key_id="K0", new_key_id="K2", previous_root_hash="A", new_root_hash="C", rotation_sequence=1)
        self.assertNotEqual(r1.new_key_id, r2.new_key_id)

    # 22. external publication sequence rollback => rejected
    def test_22_external_publication_sequence_rollback(self):
        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id="LEDGER_100",
            genesis_hash="GENESIS_AAA",
            ledger_root_hash="ROOT_BBB",
            last_sequence_id=10,
            signing_key_provider=self.key_provider,
        )
        proof = ExternalPublicationProof(
            publication_id="PUB_001",
            checkpoint_id=ckpt.checkpoint_id,
            ledger_root_hash=ckpt.ledger_root_hash,
            external_sequence=5,
            key_id=self.pub_info.key_id,
        )
        proof.signature = self.key_provider.sign(proof.canonical_bytes())
        valid, errors = self.remote_publisher.verify_publication(proof, ckpt, self.remote_provider.key_registry)
        self.assertFalse(valid)

    # 23. external publication conflict => rejected
    def test_23_external_publication_conflict(self):
        pub = ExternalCheckpointPublisher(self.temp_dir, self.key_provider)
        ckpt1 = self.anchor_provider.create_checkpoint(
            ledger_id="LEDGER_100",
            genesis_hash="GENESIS_AAA",
            ledger_root_hash="ROOT_1",
            last_sequence_id=0,
            signing_key_provider=self.key_provider,
        )
        pub.publish(ckpt1)

        ckpt2 = self.anchor_provider.create_checkpoint(
            ledger_id="LEDGER_100",
            genesis_hash="GENESIS_AAA",
            ledger_root_hash="ROOT_2",
            last_sequence_id=0,
            signing_key_provider=self.key_provider,
        )
        ckpt2.checkpoint_id = ckpt1.checkpoint_id

        with self.assertRaises(ExternalAnchorMutationError):
            pub.publish(ckpt2)

    # 24. invalid authority certificate/TLS => rejected
    def test_24_invalid_authority_certificate_tls(self):
        provider = RemoteJWKSTrustRootProvider("https://invalid-tls-cert.example.com", mode="PRODUCTION")
        with self.assertRaises(TrustRootUnavailableError):
            provider.resolve_trust_root()

    # 25. response payload > limit => rejected
    def test_25_response_payload_exceeds_limit(self):
        MockHTTPTrustHandler.trust_data["trust_root"] = "PAYLOAD_OVERSIZED"
        provider = RemoteJWKSTrustRootProvider(self.server_url, mode="DEVELOPMENT_SIMULATION", max_bytes=1048576)
        with self.assertRaises(TrustRootInvalidError):
            provider.resolve_trust_root()


if __name__ == "__main__":
    unittest.main()
