"""
Phase 4.10.14 — Real External Trust Authority Integration Security Test Suite
30 Dedicated Security and Integration Tests validating production external trust authority contracts,
trust-root pinning, receipt verification, HTTPS enforcement, WORM adapter boundaries, and fail-closed security.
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
        pass  # Suppress HTTP logging in unit tests

    def do_GET(self):
        if self.path == "/trust_root.json":
            if "trust_root" in MockHTTPTrustHandler.trust_data:
                res = MockHTTPTrustHandler.trust_data["trust_root"]
                if res == "MALFORMED_JSON":
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    self.wfile.write(b"{invalid json...")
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
            ckpt_dict = json.loads(body.decode("utf-8"))

            key_provider = MockHTTPTrustHandler.trust_data.get("server_key_provider")
            key_id = key_provider.key_id if key_provider else "REMOTE_KEY"
            fp = key_provider.fingerprint if key_provider else "REMOTE_FP"

            proof_obj = ExternalPublicationProof(
                publication_id=str(uuid.uuid4()),
                checkpoint_id=ckpt_dict.get("checkpoint_id"),
                ledger_id=ckpt_dict.get("ledger_id", ""),
                ledger_root_hash=ckpt_dict.get("ledger_root_hash"),
                genesis_hash=ckpt_dict.get("genesis_hash", ""),
                external_sequence=ckpt_dict.get("last_sequence_id", 0),
                publication_sequence=ckpt_dict.get("last_sequence_id", 0),
                trust_root_fingerprint=fp,
                trust_root_id=MockHTTPTrustHandler.trust_data.get("trust_root_id", "REMOTE_TR_100"),
                key_id=key_id,
                authority_id="REMOTE_TRANSPARENCY_AUTHORITY",
            )

            if key_provider:
                cb = proof_obj.canonical_bytes()
                proof_obj.signature = key_provider.sign(cb)

            receipt_dict = proof_obj.to_dict()
            MockHTTPTrustHandler.trust_data.setdefault("proofs", {})[ckpt_dict.get("checkpoint_id")] = receipt_dict

            self.send_response(201)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(receipt_dict).encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()


class TestPhase41014ExternalAuthorityIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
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
        self.temp_dir = tempfile.mkdtemp(prefix="test_phase_4_10_14_")
        self.storage_path = os.path.join(self.temp_dir, "ledger.jsonl")
        self.checkpoint_path = os.path.join(self.temp_dir, "checkpoint.json")

        self.key_provider = RSASigningKeyProvider(key_id_prefix="PROD_REMOTE_KEY")
        self.pub_info = self.key_provider.get_public_key_info()

        self.trust_root_id = "REMOTE_TR_100"
        root = ExternalTrustRoot(
            trust_root_id=self.trust_root_id,
            active_key_id=self.pub_info.key_id,
            public_key_fingerprint=self.pub_info.fingerprint,
            authority_id="REMOTE_AUTHORITY_ORG",
            provider_type="REMOTE_EXTERNAL",
            provenance={"trust_level": "REAL_REMOTE_AUTHORITY"},
        )
        cb = root.canonical_bytes()
        sig = self.key_provider.sign(cb)
        root.seal(sig)

        MockHTTPTrustHandler.trust_data = {
            "trust_root_id": self.trust_root_id,
            "trust_root": root.to_dict(),
            "keys": {self.pub_info.key_id: self.pub_info.to_dict()},
            "proofs": {},
            "server_key_provider": self.key_provider,
        }

        # Simulation mode provider for local dev tests
        self.remote_provider = RemoteJWKSTrustRootProvider(
            http_url=self.server_url,
            mode="DEVELOPMENT_SIMULATION",
        )
        self.remote_publisher = RemoteTransparencyLogPublisher(
            log_service_url=self.server_url,
            mode="DEVELOPMENT_SIMULATION",
        )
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

    # 1. Production configuration parsing
    def test_1_production_configuration_parsing(self):
        os.environ["FACTORY_EXTERNAL_TRUST_URL"] = "https://trust.example.com"
        os.environ["FACTORY_EXTERNAL_TRUST_MODE"] = "PRODUCTION"
        os.environ["FACTORY_EXTERNAL_TRUST_TIMEOUT"] = "3.5"

        prod = ProductionExternalTrustRootProvider()
        self.assertEqual(prod.http_url, "https://trust.example.com")
        self.assertEqual(prod.mode, "PRODUCTION")
        self.assertEqual(prod.timeout_seconds, 3.5)

        del os.environ["FACTORY_EXTERNAL_TRUST_URL"]
        del os.environ["FACTORY_EXTERNAL_TRUST_MODE"]
        del os.environ["FACTORY_EXTERNAL_TRUST_TIMEOUT"]

    # 2. Missing external authority
    def test_2_missing_external_authority(self):
        prod = ProductionExternalTrustRootProvider(http_url=None)
        with self.assertRaises(TrustRootUnavailableError):
            prod.resolve_trust_root()

    # 3. HTTPS enforcement
    def test_3_https_enforcement_in_production(self):
        with self.assertRaises(HTTPSRequiredError):
            RemoteJWKSTrustRootProvider(http_url="http://remote.trust.com", mode="PRODUCTION")

    # 4. Remote trust-root retrieval
    def test_4_remote_trust_root_retrieval(self):
        root = self.remote_provider.resolve_trust_root()
        self.assertEqual(root.trust_root_id, self.trust_root_id)
        self.assertEqual(root.active_key_id, self.pub_info.key_id)

    # 5. Trust-root signature verification
    def test_5_trust_root_signature_verification(self):
        root = self.remote_provider.resolve_trust_root()
        valid, errors = self.remote_provider.verify_trust_root(root)
        self.assertTrue(valid, f"Verification failed: {errors}")

    # 6. Trust-root fingerprint mismatch
    def test_6_trust_root_fingerprint_mismatch(self):
        pinned_prov = RemoteJWKSTrustRootProvider(
            http_url=self.server_url,
            mode="DEVELOPMENT_SIMULATION",
            pinned_fingerprint="WRONG_FINGERPRINT_HASH",
        )
        with self.assertRaises(TrustRootFingerprintMismatchError):
            pinned_prov.resolve_trust_root()

    # 7. Trust-root ID mismatch
    def test_7_trust_root_id_mismatch(self):
        pinned_prov = RemoteJWKSTrustRootProvider(
            http_url=self.server_url,
            mode="DEVELOPMENT_SIMULATION",
            pinned_trust_root_id="WRONG_TRUST_ROOT_ID",
        )
        with self.assertRaises(TrustRootIdMismatchError):
            pinned_prov.resolve_trust_root()

    # 8. Authority identity mismatch
    def test_8_authority_identity_mismatch(self):
        pinned_prov = RemoteJWKSTrustRootProvider(
            http_url=self.server_url,
            mode="DEVELOPMENT_SIMULATION",
            expected_authority_id="WRONG_AUTHORITY_ORG",
        )
        with self.assertRaises(TrustRootInvalidError):
            pinned_prov.resolve_trust_root()

    # 9. Unknown remote key
    def test_9_unknown_remote_key(self):
        k = self.remote_provider.resolve_key("NON_EXISTENT_KEY_ID")
        self.assertIsNone(k)

    # 10. Key rotation verification
    def test_10_key_rotation_verification(self):
        new_key = RSASigningKeyProvider(key_id_prefix="PROD_REMOTE_KEY_V2")
        new_pub = new_key.get_public_key_info()
        MockHTTPTrustHandler.trust_data["keys"][new_pub.key_id] = new_pub.to_dict()

        self.remote_provider.resolve_key(self.pub_info.key_id)
        self.remote_provider.resolve_key(new_pub.key_id)

        rot_mgr = KeyRotationManager()
        rot_rec = rot_mgr.rotate_keys(
            old_signer=self.key_provider,
            new_signer=new_key,
            previous_root_hash="ROOT_HASH_V1",
            new_root_hash="ROOT_HASH_V2",
            rotation_sequence=1,
        )
        valid, errors = rot_mgr.verify_rotation(rot_rec, self.remote_provider.key_registry)
        self.assertTrue(valid, f"Key rotation verification failed: {errors}")

    # 11. Invalid key rotation
    def test_11_invalid_key_rotation(self):
        new_key = RSASigningKeyProvider(key_id_prefix="PROD_REMOTE_KEY_V2")
        rot_mgr = KeyRotationManager()
        rot_rec = rot_mgr.rotate_keys(
            old_signer=self.key_provider,
            new_signer=new_key,
            previous_root_hash="ROOT_HASH_V1",
            new_root_hash="ROOT_HASH_V2",
            rotation_sequence=1,
        )
        rot_rec.signature_by_previous_key = "FORGED_SIGNATURE"
        valid, errors = rot_mgr.verify_rotation(rot_rec, self.remote_provider.key_registry)
        self.assertFalse(valid)

    # 12. Sequence rollback
    def test_12_sequence_rollback_detection(self):
        storage = PersistentLedgerStorage(self.storage_path)
        r0 = storage.append(self._create_sample_manifest("App0"))

        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id=storage.ledger_id,
            genesis_hash=r0.evidence_hash,
            ledger_root_hash=r0.ledger_root_hash,
            last_sequence_id=5,  # Claimed sequence 5 while ledger has 0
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
        self.assertEqual(res.status, LedgerVerificationStatus.ANCHOR_ROLLBACK_DETECTED)

    # 13. External checkpoint publication
    def test_13_external_checkpoint_publication(self):
        storage = PersistentLedgerStorage(self.storage_path)
        r0 = storage.append(self._create_sample_manifest("App0"))

        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id=storage.ledger_id,
            genesis_hash=r0.evidence_hash,
            ledger_root_hash=r0.ledger_root_hash,
            last_sequence_id=0,
            signing_key_provider=self.key_provider,
        )
        proof = self.remote_publisher.publish(ckpt)
        self.assertEqual(proof.checkpoint_id, ckpt.checkpoint_id)
        self.assertIsNotNone(proof.signature)

    # 14. Publication receipt verification
    def test_14_publication_receipt_verification(self):
        storage = PersistentLedgerStorage(self.storage_path)
        r0 = storage.append(self._create_sample_manifest("App0"))

        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id=storage.ledger_id,
            genesis_hash=r0.evidence_hash,
            ledger_root_hash=r0.ledger_root_hash,
            last_sequence_id=0,
            signing_key_provider=self.key_provider,
        )
        proof = self.remote_publisher.publish(ckpt)
        self.remote_provider.resolve_key(self.pub_info.key_id)

        valid, errors = self.remote_publisher.verify_publication(
            proof, ckpt, self.remote_provider.key_registry
        )
        self.assertTrue(valid, f"Receipt verification failed: {errors}")

    # 15. Receipt mutation
    def test_15_receipt_mutation_rejection(self):
        storage = PersistentLedgerStorage(self.storage_path)
        r0 = storage.append(self._create_sample_manifest("App0"))

        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id=storage.ledger_id,
            genesis_hash=r0.evidence_hash,
            ledger_root_hash=r0.ledger_root_hash,
            last_sequence_id=0,
            signing_key_provider=self.key_provider,
        )
        proof = self.remote_publisher.publish(ckpt)
        proof.ledger_root_hash = "MUTATED_ROOT_HASH"

        valid, errors = self.remote_publisher.verify_publication(
            proof, ckpt, self.remote_provider.key_registry
        )
        self.assertFalse(valid)

    # 16. Receipt replay
    def test_16_receipt_replay_detection(self):
        storage = PersistentLedgerStorage(self.storage_path)
        r0 = storage.append(self._create_sample_manifest("App0"))

        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id=storage.ledger_id,
            genesis_hash=r0.evidence_hash,
            ledger_root_hash=r0.ledger_root_hash,
            last_sequence_id=10,
            signing_key_provider=self.key_provider,
        )
        proof = self.remote_publisher.publish(ckpt)
        proof.external_sequence = 2  # Replayed stale sequence

        valid, errors = self.remote_publisher.verify_publication(
            proof, ckpt, self.remote_provider.key_registry
        )
        self.assertFalse(valid)

    # 17. Receipt sequence rollback
    def test_17_receipt_sequence_rollback(self):
        storage = PersistentLedgerStorage(self.storage_path)
        r0 = storage.append(self._create_sample_manifest("App0"))

        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id=storage.ledger_id,
            genesis_hash=r0.evidence_hash,
            ledger_root_hash=r0.ledger_root_hash,
            last_sequence_id=0,
            signing_key_provider=self.key_provider,
        )
        proof = self.remote_publisher.publish(ckpt)
        proof.external_sequence = -1
        valid, errors = self.remote_publisher.verify_publication(
            proof, ckpt, self.remote_provider.key_registry
        )
        self.assertFalse(valid)

    # 18. External root substitution
    def test_18_external_root_substitution_rejection(self):
        storage = PersistentLedgerStorage(self.storage_path)
        r0 = storage.append(self._create_sample_manifest("App0"))

        ckpt = self.anchor_provider.create_checkpoint(
            ledger_id=storage.ledger_id,
            genesis_hash=r0.evidence_hash,
            ledger_root_hash="SUBSTITUTED_ROOT_HASH",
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

    # 19. External checkpoint substitution
    def test_19_external_checkpoint_substitution(self):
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

    # 20. Whole workspace replacement
    def test_20_whole_workspace_replacement_rejection(self):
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

    # 21. Local key registry replacement
    def test_21_local_key_registry_replacement_override(self):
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
        self.assertTrue(res.valid)  # Remote provider key registry overrides local registry

    # 22. Local configuration replacement
    def test_22_local_configuration_replacement(self):
        pinned_prov = RemoteJWKSTrustRootProvider(
            http_url=self.server_url,
            mode="DEVELOPMENT_SIMULATION",
            pinned_key_id=self.pub_info.key_id,
        )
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
            external_trust_provider=pinned_prov,
        )
        self.assertTrue(res.valid)

    # 23. Remote authority unavailable
    def test_23_remote_authority_unavailable(self):
        bad_prov = RemoteJWKSTrustRootProvider("http://127.0.0.1:59999", mode="DEVELOPMENT_SIMULATION")
        with self.assertRaises(TrustRootUnavailableError):
            bad_prov.resolve_trust_root()

    # 24. Remote authority malformed
    def test_24_remote_authority_malformed_json(self):
        MockHTTPTrustHandler.trust_data["trust_root"] = "MALFORMED_JSON"
        prov = RemoteJWKSTrustRootProvider(self.server_url, mode="DEVELOPMENT_SIMULATION")
        with self.assertRaises(TrustRootUnavailableError):
            prov.resolve_trust_root()

    # 25. Remote authority timeout
    def test_25_remote_authority_timeout(self):
        prov = RemoteJWKSTrustRootProvider("http://10.255.255.1:59999", timeout_seconds=0.1, mode="DEVELOPMENT_SIMULATION")
        with self.assertRaises(TrustRootUnavailableError):
            prov.resolve_trust_root()

    # 26. External WORM unavailable
    def test_26_external_worm_unavailable_in_production(self):
        worm = ExternalWORMStore(mode="PRODUCTION", worm_url=None)
        with self.assertRaises(ExternalWORMUnavailableError):
            worm.put_immutable("test.dat", b"DATA")

    # 27. Local WORM is NOT classified as external
    def test_27_local_worm_classification(self):
        worm_dir = os.path.join(self.temp_dir, "worm_sim")
        worm = ExternalWORMStore(base_dir=worm_dir, mode="LOCAL_SIMULATION")
        self.assertEqual(worm.mode, "LOCAL_SIMULATION")
        target = worm.put_immutable("file1.dat", b"DATA_CONTENT")
        self.assertTrue(os.path.exists(target))
        with self.assertRaises(ExternalAnchorMutationError):
            worm.put_immutable("file1.dat", b"MUTATED_CONTENT")

    # 28. Production mode refuses localhost
    def test_28_production_mode_refuses_localhost(self):
        with self.assertRaises(HTTPSRequiredError):
            RemoteJWKSTrustRootProvider(http_url=f"https://127.0.0.1:{self.port}", mode="PRODUCTION")

    # 29. Production mode refuses HTTP
    def test_29_production_mode_refuses_http(self):
        with self.assertRaises(HTTPSRequiredError):
            RemoteJWKSTrustRootProvider(http_url="http://remote.trust.authority", mode="PRODUCTION")

    # 30. Full fail-closed integration test
    def test_30_full_fail_closed_integration_test(self):
        # 1. Unconfigured Production Provider -> Fail Closed
        prod_unconfig = ProductionExternalTrustRootProvider(http_url=None)
        with self.assertRaises(TrustRootUnavailableError):
            prod_unconfig.resolve_trust_root()

        # 2. Refuses non-HTTPS in Production -> Fail Closed
        with self.assertRaises(HTTPSRequiredError):
            ProductionExternalTrustRootProvider(http_url="http://remote.trust.org", mode="PRODUCTION").resolve_trust_root()

        # 3. Forged Checkpoint -> Fail Closed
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


if __name__ == "__main__":
    unittest.main()
