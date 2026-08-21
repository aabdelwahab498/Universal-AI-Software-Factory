"""
Cryptographic Evidence Manifest & Independent Verifier (v1.0.0)
Phase 4.10.4 — Immutable Runtime Evidence Chain Hardening
"""

from __future__ import annotations
import dataclasses
from dataclasses import dataclass, field
import hashlib
import json
import os
import uuid
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional, Tuple


def canonicalize_dict(d: Dict[str, Any]) -> bytes:
    """
    Serializes a dictionary to canonical JSON bytes.
    Rules: sorted keys, compact separators (',', ':'), UTF-8 encoded.
    """
    return json.dumps(d, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


@dataclass
class ArtifactEvidence:
    logical_name: str
    relative_path: str
    absolute_path: str
    size_bytes: int
    sha256: str
    content_type: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "logical_name": self.logical_name,
            "relative_path": self.relative_path,
            "absolute_path": self.absolute_path,
            "size_bytes": self.size_bytes,
            "sha256": self.sha256,
            "content_type": self.content_type,
        }


@dataclass
class ProcessEvidence:
    executable: str
    command: List[str]
    cwd: str
    pythonpath: str
    pid: int
    artifact_sha256: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "executable": self.executable,
            "command": self.command,
            "cwd": self.cwd,
            "pythonpath": self.pythonpath,
            "pid": self.pid,
            "artifact_sha256": self.artifact_sha256,
        }


@dataclass
class NetworkEvidence:
    host: str
    port: int
    listening: bool
    owning_pid: int
    ownership_proven: bool

    def to_dict(self) -> Dict[str, Any]:
        return {
            "host": self.host,
            "port": self.port,
            "listening": self.listening,
            "owning_pid": self.owning_pid,
            "ownership_proven": self.ownership_proven,
        }


@dataclass
class HttpEvidence:
    method: str
    url: str
    status_code: int
    content_type: str
    response_sha256: str
    response_identity: str
    module_file: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "method": self.method,
            "url": self.url,
            "status_code": self.status_code,
            "content_type": self.content_type,
            "response_sha256": self.response_sha256,
            "response_identity": self.response_identity,
            "module_file": self.module_file,
        }


@dataclass
class TransformationRuleRecord:
    rule_id: str
    source_pattern: str
    replacement: str
    order: int

    def to_dict(self) -> Dict[str, Any]:
        return {
            "rule_id": self.rule_id,
            "source_pattern": self.source_pattern,
            "replacement": self.replacement,
            "order": self.order,
        }


@dataclass
class DatabaseEvidence:
    engine: str
    artifact_path: str
    original_sha256: str
    transformed_sha256: Optional[str] = None
    transformation_rules: List[TransformationRuleRecord] = field(default_factory=list)
    schema_created: bool = True
    seed_executed: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return {
            "engine": self.engine,
            "artifact_path": self.artifact_path,
            "original_sha256": self.original_sha256,
            "transformed_sha256": self.transformed_sha256,
            "transformation_rules": [r.to_dict() for r in self.transformation_rules],
            "schema_created": self.schema_created,
            "seed_executed": self.seed_executed,
        }


@dataclass
class EvidenceManifest:
    manifest_version: str = "1.0.0"
    evidence_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    generated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    project_name: str = ""
    specification_fingerprint: str = ""
    output_dir: str = ""
    artifacts: List[ArtifactEvidence] = field(default_factory=list)
    process: Optional[ProcessEvidence] = None
    network: Optional[NetworkEvidence] = None
    http: Optional[HttpEvidence] = None
    database: List[DatabaseEvidence] = field(default_factory=list)
    previous_hash: Optional[str] = None
    evidence_hash: Optional[str] = None
    chain_hash: Optional[str] = None
    verification_status: str = "UNVERIFIED"

    def to_dict(self, include_hashes: bool = True) -> Dict[str, Any]:
        return {
            "manifest_version": self.manifest_version,
            "evidence_id": self.evidence_id,
            "generated_at": self.generated_at,
            "project_name": self.project_name,
            "specification_fingerprint": self.specification_fingerprint,
            "output_dir": self.output_dir,
            "artifacts": [a.to_dict() for a in self.artifacts],
            "process": self.process.to_dict() if self.process else None,
            "network": self.network.to_dict() if self.network else None,
            "http": self.http.to_dict() if self.http else None,
            "database": [d.to_dict() for d in self.database],
            "previous_hash": self.previous_hash,
            "evidence_hash": self.evidence_hash if include_hashes else None,
            "chain_hash": self.chain_hash if include_hashes else None,
            "verification_status": self.verification_status,
        }

    def canonical_bytes(self) -> bytes:
        """Generates canonical bytes with evidence_hash and chain_hash set to None for self-hashing."""
        d = self.to_dict(include_hashes=False)
        return canonicalize_dict(d)

    def finalize(self, previous_hash: Optional[str] = None) -> EvidenceManifest:
        """
        Computes evidence_hash and chain_hash deterministically and seals manifest.
        Self-hashing rule: evidence_hash is computed over canonical dict where evidence_hash=None and chain_hash=None.
        """
        self.previous_hash = previous_hash
        self.verification_status = "FINALIZED"
        cb = self.canonical_bytes()
        self.evidence_hash = hashlib.sha256(cb).hexdigest()
        chain_input = f"{self.previous_hash or 'NULL'}:{self.evidence_hash}:{self.manifest_version}"
        self.chain_hash = hashlib.sha256(chain_input.encode("utf-8")).hexdigest()
        return self


@dataclass
class EvidenceVerificationResult:
    valid: bool
    checks_passed: int
    checks_total: int
    errors: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "valid": self.valid,
            "checks_passed": self.checks_passed,
            "checks_total": self.checks_total,
            "errors": self.errors,
        }


class EvidenceVerifier:
    """
    Independent Evidence Verifier.
    Recomputes hashes, canonical bytes, disk artifact SHA-256s, and cross-model invariants.
    Does NOT trust status fields.
    """

    def verify(self, manifest: EvidenceManifest) -> EvidenceVerificationResult:
        errors: List[str] = []
        checks_passed = 0
        checks_total = 0

        # Check 1: Recompute evidence_hash from canonical bytes
        checks_total += 1
        cb = manifest.canonical_bytes()
        expected_ev_hash = hashlib.sha256(cb).hexdigest()
        if manifest.evidence_hash != expected_ev_hash:
            errors.append(
                f"Evidence hash mismatch: manifest contains '{manifest.evidence_hash}', computed '{expected_ev_hash}'."
            )
        else:
            checks_passed += 1

        # Check 2: Recompute chain_hash
        checks_total += 1
        chain_input = f"{manifest.previous_hash or 'NULL'}:{manifest.evidence_hash}:{manifest.manifest_version}"
        expected_chain_hash = hashlib.sha256(chain_input.encode("utf-8")).hexdigest()
        if manifest.chain_hash != expected_chain_hash:
            errors.append(
                f"Chain hash mismatch: manifest contains '{manifest.chain_hash}', computed '{expected_chain_hash}'."
            )
        else:
            checks_passed += 1

        # Check 3: Verify disk artifacts
        artifact_by_name: Dict[str, ArtifactEvidence] = {}
        for art in manifest.artifacts:
            checks_total += 1
            artifact_by_name[art.logical_name] = art
            if not os.path.exists(art.absolute_path):
                errors.append(f"Artifact file missing at absolute_path '{art.absolute_path}'.")
                continue

            try:
                actual_size = os.path.getsize(art.absolute_path)
                if actual_size != art.size_bytes:
                    errors.append(
                        f"Artifact '{art.logical_name}' size mismatch: expected {art.size_bytes}, found {actual_size}."
                    )
                    continue

                with open(art.absolute_path, "rb") as f:
                    actual_sha256 = hashlib.sha256(f.read()).hexdigest()
                if actual_sha256 != art.sha256:
                    errors.append(
                        f"Artifact '{art.logical_name}' SHA-256 mismatch: manifest contains '{art.sha256}', computed '{actual_sha256}'."
                    )
                else:
                    checks_passed += 1
            except Exception as e:
                errors.append(f"Failed to inspect artifact '{art.logical_name}': {e}")

        # Check 4: Process <-> Artifact hash binding invariant
        if manifest.process:
            checks_total += 1
            app_art = artifact_by_name.get("app/main.py")
            if app_art:
                if manifest.process.artifact_sha256 != app_art.sha256:
                    errors.append(
                        f"Process artifact_sha256 '{manifest.process.artifact_sha256}' does not match app/main.py artifact SHA-256 '{app_art.sha256}'."
                    )
                else:
                    checks_passed += 1
            else:
                errors.append("Process evidence recorded but 'app/main.py' missing from artifacts manifest.")

        # Check 5: Process <-> Network PID ownership invariant
        if manifest.process and manifest.network:
            checks_total += 1
            if manifest.network.owning_pid != manifest.process.pid:
                errors.append(
                    f"Network owning_pid {manifest.network.owning_pid} does not match process.pid {manifest.process.pid}."
                )
            elif not manifest.network.ownership_proven:
                errors.append("Network evidence ownership_proven flag is False.")
            else:
                checks_passed += 1

        # Check 6: HTTP identity matching
        if manifest.http:
            checks_total += 1
            if manifest.http.response_identity != manifest.project_name:
                errors.append(
                    f"HTTP response_identity '{manifest.http.response_identity}' does not match manifest project_name '{manifest.project_name}'."
                )
            elif manifest.http.status_code != 200:
                errors.append(f"HTTP status_code is {manifest.http.status_code}, expected 200.")
            else:
                checks_passed += 1

        # Check 7: Database original artifact hash matching
        for db_ev in manifest.database:
            checks_total += 1
            matching_art = None
            for art in manifest.artifacts:
                if os.path.samefile(art.absolute_path, db_ev.artifact_path) if os.path.exists(art.absolute_path) and os.path.exists(db_ev.artifact_path) else art.absolute_path == db_ev.artifact_path:
                    matching_art = art
                    break
            if matching_art and matching_art.sha256 != db_ev.original_sha256:
                errors.append(
                    f"Database original_sha256 '{db_ev.original_sha256}' does not match artifact SHA-256 '{matching_art.sha256}'."
                )
            else:
                checks_passed += 1

        valid = (len(errors) == 0) and (checks_passed == checks_total)
        return EvidenceVerificationResult(
            valid=valid,
            checks_passed=checks_passed,
            checks_total=checks_total,
            errors=errors,
        )
