"""
Phase 4.10.4 — Cryptographic Evidence Manifest & Tamper Detection Test Suite
"""

from __future__ import annotations
import ast
import hashlib
import json
import os
import shutil
import sys
import tempfile
import time
import unittest

from models.project_spec import (
    FullStackProjectSpecification,
    DomainSpecification,
    DomainEntity,
    DomainEntityField,
    BackendSpecification,
    DatabaseSpecification,
)
from orchestration.master_factory import MasterApplicationFactory
from verification.process_runner import ProcessRunner, find_free_port
from verification.http_smoke_tester import HttpSmokeTester
from verification.database_runtime_tester import DatabaseRuntimeTester
from verification.runtime_result import RuntimeLevelStatus
from verification.evidence_manifest import (
    ArtifactEvidence,
    ProcessEvidence,
    NetworkEvidence,
    HttpEvidence,
    TransformationRuleRecord,
    DatabaseEvidence,
    EvidenceManifest,
    EvidenceVerifier,
    canonicalize_dict,
)


class TestEvidenceManifest(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp(prefix="test_manifest_")

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_canonical_serialization_determinism(self):
        """Test canonical JSON serialization is deterministic regardless of key insertion order."""
        dict1 = {"b": 2, "a": 1, "c": [3, 2, 1]}
        dict2 = {"a": 1, "c": [3, 2, 1], "b": 2}

        bytes1 = canonicalize_dict(dict1)
        bytes2 = canonicalize_dict(dict2)

        self.assertEqual(bytes1, bytes2)
        self.assertEqual(hashlib.sha256(bytes1).hexdigest(), hashlib.sha256(bytes2).hexdigest())

    def test_self_hashing_manifest(self):
        """Test that manifest finalization computes evidence_hash and chain_hash deterministically."""
        manifest = EvidenceManifest(
            project_name="TestApp",
            specification_fingerprint="abc123sha256",
            output_dir=self.temp_dir,
            evidence_id="static-id-for-testing",
            generated_at="2026-08-13T00:00:00Z",
        )
        manifest.finalize(previous_hash="PREV_CHAIN_HASH_123")

        self.assertIsNotNone(manifest.evidence_hash)
        self.assertIsNotNone(manifest.chain_hash)
        self.assertEqual(len(manifest.evidence_hash), 64)
        self.assertEqual(len(manifest.chain_hash), 64)

        # Verify recomputation
        verifier = EvidenceVerifier()
        cb = manifest.canonical_bytes()
        expected_ev_hash = hashlib.sha256(cb).hexdigest()
        self.assertEqual(manifest.evidence_hash, expected_ev_hash)

    def test_clean_room_cryptographic_manifest_reproduction(self):
        """Phase 4.10.4: Clean-room run constructing and verifying a finalized EvidenceManifest."""
        out_dir = os.path.join(self.temp_dir, "clean_room_manifest")
        spec = FullStackProjectSpecification(
            project_name="CryptoManifestApp",
            domain=DomainSpecification(
                entities=[
                    DomainEntity(
                        entity_name="Item",
                        fields=[
                            DomainEntityField("id", "uuid", is_primary_key=True),
                            DomainEntityField("name", "string", is_required=True),
                        ],
                    )
                ]
            ),
            backend=BackendSpecification(language="python", framework="fastapi"),
            database=DatabaseSpecification(engine="postgresql"),
        )
        factory = MasterApplicationFactory()
        result = factory.generate_application(spec, output_dir=out_dir)
        self.assertEqual(result.state.value, "SUCCESS")

        app_path = os.path.join(out_dir, "app", "main.py")
        schema_path = os.path.join(out_dir, "database", "schema.sql")
        seed_path = os.path.join(out_dir, "database", "seed.sql")

        with open(app_path, "rb") as f:
            app_bytes = f.read()
            app_hash = hashlib.sha256(app_bytes).hexdigest()
        with open(schema_path, "rb") as f:
            schema_bytes = f.read()
            schema_hash = hashlib.sha256(schema_bytes).hexdigest()

        spec_bytes = canonicalize_dict(spec.to_dict())
        spec_hash = hashlib.sha256(spec_bytes).hexdigest()

        # Build Manifest
        manifest = EvidenceManifest(
            project_name="CryptoManifestApp",
            specification_fingerprint=spec_hash,
            output_dir=out_dir,
            artifacts=[
                ArtifactEvidence(
                    logical_name="app/main.py",
                    relative_path="app/main.py",
                    absolute_path=app_path,
                    size_bytes=len(app_bytes),
                    sha256=app_hash,
                    content_type="PYTHON",
                ),
                ArtifactEvidence(
                    logical_name="database/schema.sql",
                    relative_path="database/schema.sql",
                    absolute_path=schema_path,
                    size_bytes=len(schema_bytes),
                    sha256=schema_hash,
                    content_type="SQL",
                ),
            ],
        )

        # Database Verification
        db_tester = DatabaseRuntimeTester()
        sqlite_res = db_tester.test_sqlite(
            ddl_sql=schema_bytes.decode("utf-8"), seed_sql=open(seed_path, "r", encoding="utf-8").read()
        )
        manifest.database.append(
            DatabaseEvidence(
                engine="sqlite",
                artifact_path=schema_path,
                original_sha256=schema_hash,
                transformation_rules=[
                    TransformationRuleRecord(
                        rule_id="PG_UUID_TO_SQLITE_TEXT",
                        source_pattern="UUID PRIMARY KEY",
                        replacement="TEXT PRIMARY KEY",
                        order=1,
                    )
                ],
                schema_created=sqlite_res.schema_created,
                seed_executed=sqlite_res.records_modified > 0,
            )
        )

        # Process & HTTP Execution
        port = find_free_port()
        env = os.environ.copy()
        env["PYTHONPATH"] = out_dir
        cmd = [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(port)]
        runner = ProcessRunner(
            cmd, working_dir=out_dir, env=env, port=port, artifact_path=app_path, artifact_sha256=app_hash
        )

        try:
            runner.start()
            p_res = runner.wait_until_ready(timeout=10.0)
            self.assertEqual(p_res.status, RuntimeLevelStatus.PROVEN)

            manifest.process = ProcessEvidence(
                executable=sys.executable,
                command=cmd,
                cwd=out_dir,
                pythonpath=out_dir,
                pid=p_res.pid,
                artifact_sha256=app_hash,
            )
            manifest.network = NetworkEvidence(
                host="127.0.0.1",
                port=port,
                listening=True,
                owning_pid=p_res.pid,
                ownership_proven=p_res.port_ownership_proven,
            )

            tester = HttpSmokeTester(host="127.0.0.1", port=port)
            h_res = tester.request(path="/health", expected_status=200)
            self.assertEqual(h_res.status_code, 200)

            resp_hash = hashlib.sha256(h_res.response_body.encode("utf-8")).hexdigest()
            payload = json.loads(h_res.response_body)

            manifest.http = HttpEvidence(
                method="GET",
                url=f"http://127.0.0.1:{port}/health",
                status_code=200,
                content_type="application/json",
                response_sha256=resp_hash,
                response_identity=payload.get("service", ""),
                module_file=payload.get("module_file"),
            )
        finally:
            runner.stop()

        # Finalize and Verify
        manifest.finalize(previous_hash=None)
        verifier = EvidenceVerifier()
        v_res = verifier.verify(manifest)

        self.assertTrue(v_res.valid, f"Evidence verification failed: {v_res.errors}")
        self.assertEqual(len(v_res.errors), 0)

    def test_tamper_detection_artifact_modification(self):
        """Test A: Verifier detects if 1 byte of disk artifact is modified after manifest creation."""
        app_path = os.path.join(self.temp_dir, "main.py")
        with open(app_path, "wb") as f:
            f.write(b"def original(): pass")

        with open(app_path, "rb") as f:
            app_bytes = f.read()
            app_hash = hashlib.sha256(app_bytes).hexdigest()

        manifest = EvidenceManifest(
            project_name="TamperApp",
            artifacts=[
                ArtifactEvidence(
                    logical_name="app/main.py",
                    relative_path="app/main.py",
                    absolute_path=app_path,
                    size_bytes=len(app_bytes),
                    sha256=app_hash,
                    content_type="PYTHON",
                )
            ],
        )
        manifest.finalize()

        # Tamper disk file
        with open(app_path, "wb") as f:
            f.write(b"def tampered(): pass")

        verifier = EvidenceVerifier()
        v_res = verifier.verify(manifest)
        self.assertFalse(v_res.valid)
        self.assertTrue(any("size mismatch" in e or "SHA-256 mismatch" in e for e in v_res.errors))

    def test_tamper_detection_field_modification(self):
        """Test B: Verifier detects if manifest field (PID) is modified after finalization."""
        manifest = EvidenceManifest(
            project_name="TamperApp",
            evidence_id="static_id",
            process=ProcessEvidence(
                executable="python", command=["python"], cwd=".", pythonpath=".", pid=1234, artifact_sha256="abc"
            ),
        )
        manifest.finalize()

        # Tamper PID after finalization
        manifest.process.pid = 9999

        verifier = EvidenceVerifier()
        v_res = verifier.verify(manifest)
        self.assertFalse(v_res.valid)
        self.assertTrue(any("Evidence hash mismatch" in e for e in v_res.errors))

    def test_tamper_detection_evidence_hash_modification(self):
        """Test C: Verifier detects if evidence_hash itself is altered."""
        manifest = EvidenceManifest(project_name="TamperApp", evidence_id="static_id")
        manifest.finalize()

        # Tamper evidence_hash
        manifest.evidence_hash = "0000000000000000000000000000000000000000000000000000000000000000"

        verifier = EvidenceVerifier()
        v_res = verifier.verify(manifest)
        self.assertFalse(v_res.valid)
        self.assertTrue(any("Evidence hash mismatch" in e for e in v_res.errors))

    def test_tamper_detection_chain_hash_modification(self):
        """Test D: Verifier detects if chain_hash is altered."""
        manifest = EvidenceManifest(project_name="TamperApp", evidence_id="static_id")
        manifest.finalize()

        # Tamper chain_hash
        manifest.chain_hash = "1111111111111111111111111111111111111111111111111111111111111111"

        verifier = EvidenceVerifier()
        v_res = verifier.verify(manifest)
        self.assertFalse(v_res.valid)
        self.assertTrue(any("Chain hash mismatch" in e for e in v_res.errors))
