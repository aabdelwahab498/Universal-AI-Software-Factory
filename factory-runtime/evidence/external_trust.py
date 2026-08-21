"""
External Root-of-Trust, Key Rotation & Immutable Checkpoint Architecture (v1.0.0)
Phase 4.10.14 — Real External Trust Authority Integration Implementation
"""

from __future__ import annotations
import dataclasses
from dataclasses import dataclass, field
import hashlib
import json
import os
import uuid
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional, Tuple

# pyrefly: ignore [missing-import]
from verification.evidence_manifest import canonicalize_dict
# pyrefly: ignore [missing-import]
from .ledger_key_management import PublicKeyInfo, TrustedKeyRegistry, TrustedSigningKeyProvider, RSASigningKeyProvider
# pyrefly: ignore [missing-import]
from .ledger_checkpoint import LedgerCheckpoint, ExternalSignedAnchorProvider, TrustedAnchorMutationError
# pyrefly: ignore [missing-import]
from .ledger_anchor import AnchorError, AnchorMissingError


import urllib.request
import urllib.error

class ExternalTrustError(AnchorError):
    """Base exception for external trust operations."""
    pass


class TrustRootUnavailableError(ExternalTrustError):
    """Raised when the external trust root cannot be resolved."""
    pass


class TrustRootInvalidError(ExternalTrustError):
    """Raised when the external trust root fails verification."""
    pass


class TrustRootRollbackError(ExternalTrustError):
    """Raised when a trust root sequence regression is detected."""
    pass


class TrustRootKeyMismatchError(ExternalTrustError):
    """Raised when a key is not recognized by the external trust root."""
    pass


class TrustRootIdMismatchError(TrustRootInvalidError):
    """Raised when the resolved trust root ID does not match the pinned expectation."""
    pass


class TrustRootFingerprintMismatchError(TrustRootInvalidError):
    """Raised when the active public key fingerprint does not match the pinned expectation."""
    pass


class ExternalRollbackError(ExternalTrustError):
    """Raised when an external sequence rollback is detected."""
    pass


class ExternalConflictError(ExternalTrustError):
    """Raised when conflicting external roots or checkpoints are detected."""
    pass


class ExternalWORMUnavailableError(ExternalTrustError):
    """Raised when a real external WORM backend is required in production but unavailable."""
    pass


class HTTPSRequiredError(ExternalTrustError):
    """Raised when HTTP is used in PRODUCTION mode instead of HTTPS."""
    pass


class ExternalAnchorMutationError(ExternalTrustError):
    """Raised when an illegal mutation or overwrite of an immutable store is attempted."""
    pass


class ExternalTrustUnavailableError(TrustRootUnavailableError):
    """Alias for fail-closed external trust network unavailability."""
    pass


class ExternalTrustInvalidError(TrustRootInvalidError):
    """Alias for fail-closed invalid external trust root structure or signature."""
    pass


class ExternalPublicationMissingError(ExternalTrustError):
    """Raised when external publication proof is missing."""
    pass


class ExternalPublicationMismatchError(ExternalTrustError):
    """Raised when external publication proof parameters mismatch checkpoint."""
    pass


class ExternalReceiptInvalidError(ExternalTrustError):
    """Raised when an external authority publication receipt fails signature verification."""
    pass


class ExternalWORMViolationError(ExternalAnchorMutationError):
    """Raised when an immutable store mutation or deletion is attempted."""
    pass


@dataclass
class ExternalTrustRoot:
    trust_root_id: str
    root_version: str = "1.0.0"
    active_key_id: str = ""
    public_key_fingerprint: str = ""
    algorithm: str = "rsa-1024-sha256"
    issued_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    expires_at: str = "2099-12-31T23:59:59Z"
    previous_root_hash: Optional[str] = None
    root_sequence: int = 0
    provenance: Dict[str, Any] = field(default_factory=dict)
    signature: Optional[str] = None
    authority_id: str = "AUTHORITY_UNSPECIFIED"
    provider_type: str = "REMOTE_EXTERNAL"
    public_key: Optional[Dict[str, Any]] = None

    def to_dict(self, include_signature: bool = True) -> Dict[str, Any]:
        return {
            "trust_root_id": self.trust_root_id,
            "root_version": self.root_version,
            "active_key_id": self.active_key_id,
            "public_key_fingerprint": self.public_key_fingerprint,
            "algorithm": self.algorithm,
            "issued_at": self.issued_at,
            "expires_at": self.expires_at,
            "previous_root_hash": self.previous_root_hash,
            "root_sequence": self.root_sequence,
            "provenance": self.provenance,
            "authority_id": self.authority_id,
            "provider_type": self.provider_type,
            "public_key": self.public_key,
            "signature": self.signature if include_signature else None,
        }

    def canonical_bytes(self) -> bytes:
        d = self.to_dict(include_signature=False)
        return canonicalize_dict(d)

    def seal(self, signature_hex: str) -> ExternalTrustRoot:
        self.signature = signature_hex
        return self

    def is_valid_at(self, current_iso: Optional[str] = None) -> bool:
        if not self.expires_at:
            return True
        ref = current_iso or datetime.now(timezone.utc).isoformat()
        return ref <= self.expires_at


class ExternalTrustRootProvider:
    """Abstract provider interface for external trust root resolution."""

    def resolve_trust_root(self) -> ExternalTrustRoot:
        raise NotImplementedError

    def resolve_key(self, key_id: str) -> Optional[PublicKeyInfo]:
        raise NotImplementedError

    def verify_trust_root(self, trust_root: ExternalTrustRoot) -> Tuple[bool, List[str]]:
        raise NotImplementedError

    def get_root_version(self) -> str:
        raise NotImplementedError

    def get_root_sequence(self) -> int:
        raise NotImplementedError


class ExternalAnchorSimulationProvider(ExternalTrustRootProvider):
    """
    Deterministic External-Trust Simulation Provider.
    Stores external trust root and public keys OUTSIDE the repository workspace (e.g. in temp/external dir).
    Explicitly classified as EXTERNAL_ANCHOR_SIMULATION (NOT production external immutability).
    """

    def __init__(self, external_store_dir: str, signing_key_provider: TrustedSigningKeyProvider):
        self.external_dir = external_store_dir
        os.makedirs(self.external_dir, exist_ok=True)
        self.signing_key = signing_key_provider
        self.pub_info = signing_key_provider.get_public_key_info()

        self._root_file = os.path.join(self.external_dir, "external_trust_root.json")
        self._keys_file = os.path.join(self.external_dir, "external_keys.json")

        self.key_registry = TrustedKeyRegistry()
        self.key_registry.register_public_key(self.pub_info)

        self._init_simulation_store()

    def _init_simulation_store(self):
        root = ExternalTrustRoot(
            trust_root_id=str(uuid.uuid4()),
            active_key_id=self.pub_info.key_id,
            public_key_fingerprint=self.pub_info.fingerprint,
            authority_id="LOCAL_SIMULATION_AUTHORITY",
            provider_type="LOCAL_SIMULATION",
            provenance={
                "trust_level": "EXTERNAL_ANCHOR_SIMULATION",
                "external_immutability": "NOT_YET_PROVEN",
                "store_location": self.external_dir,
            },
        )
        cb = root.canonical_bytes()
        sig = self.signing_key.sign(cb)
        root.seal(sig)

        with open(self._root_file, "w", encoding="utf-8") as f:
            json.dump(root.to_dict(), f, indent=2)

        keys_data = {self.pub_info.key_id: self.pub_info.to_dict()}
        with open(self._keys_file, "w", encoding="utf-8") as f:
            json.dump(keys_data, f, indent=2)

    def resolve_trust_root(self) -> ExternalTrustRoot:
        if not os.path.exists(self._root_file):
            raise TrustRootUnavailableError(f"External trust root missing at '{self._root_file}'.")

        with open(self._root_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        return ExternalTrustRoot(
            trust_root_id=data["trust_root_id"],
            root_version=data.get("root_version", "1.0.0"),
            active_key_id=data["active_key_id"],
            public_key_fingerprint=data["public_key_fingerprint"],
            algorithm=data.get("algorithm", "rsa-1024-sha256"),
            issued_at=data.get("issued_at", ""),
            expires_at=data.get("expires_at", "2099-12-31T23:59:59Z"),
            previous_root_hash=data.get("previous_root_hash"),
            root_sequence=data.get("root_sequence", 0),
            provenance=data.get("provenance", {}),
            signature=data.get("signature"),
            authority_id=data.get("authority_id", "LOCAL_SIMULATION_AUTHORITY"),
            provider_type=data.get("provider_type", "LOCAL_SIMULATION"),
            public_key=data.get("public_key"),
        )

    def resolve_key(self, key_id: str) -> Optional[PublicKeyInfo]:
        if not os.path.exists(self._keys_file):
            return None
        with open(self._keys_file, "r", encoding="utf-8") as f:
            data = json.load(f)
        k = data.get(key_id)
        if not k:
            return None
        return PublicKeyInfo(
            key_id=k["key_id"],
            algorithm=k["algorithm"],
            public_exponent=k["public_exponent"],
            modulus=k["modulus"],
            fingerprint=k["fingerprint"],
            provenance=k.get("provenance", "EXTERNAL_TRUST_ROOT"),
        )

    def register_key(self, pub_info: PublicKeyInfo):
        with open(self._keys_file, "r", encoding="utf-8") as f:
            data = json.load(f)
        data[pub_info.key_id] = pub_info.to_dict()
        with open(self._keys_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        self.key_registry.register_public_key(pub_info)

    def verify_trust_root(self, trust_root: ExternalTrustRoot) -> Tuple[bool, List[str]]:
        errors: List[str] = []
        if not trust_root.signature:
            errors.append("TRUST_ROOT_INVALID: Missing signature")
            return False, errors

        pub_info = self.resolve_key(trust_root.active_key_id)
        if not pub_info:
            errors.append(f"TRUST_ROOT_KEY_MISMATCH: Key '{trust_root.active_key_id}' not found in external root.")
            return False, errors

        cb = trust_root.canonical_bytes()
        valid = self.key_registry.verify_signature(trust_root.active_key_id, cb, trust_root.signature)
        if not valid:
            errors.append("TRUST_ROOT_INVALID: Signature verification failed.")

        return len(errors) == 0, errors

    def get_root_version(self) -> str:
        return self.resolve_trust_root().root_version

    def get_root_sequence(self) -> int:
        return self.resolve_trust_root().root_sequence


@dataclass
class KeyRotationRecord:
    rotation_id: str
    previous_key_id: str
    new_key_id: str
    previous_root_hash: str
    new_root_hash: str
    rotation_sequence: int
    effective_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    signature_by_previous_key: Optional[str] = None
    signature_by_new_key: Optional[str] = None

    def to_dict(self, include_signatures: bool = True) -> Dict[str, Any]:
        return {
            "rotation_id": self.rotation_id,
            "previous_key_id": self.previous_key_id,
            "new_key_id": self.new_key_id,
            "previous_root_hash": self.previous_root_hash,
            "new_root_hash": self.new_root_hash,
            "rotation_sequence": self.rotation_sequence,
            "effective_at": self.effective_at,
            "signature_by_previous_key": self.signature_by_previous_key if include_signatures else None,
            "signature_by_new_key": self.signature_by_new_key if include_signatures else None,
        }

    def canonical_bytes(self) -> bytes:
        d = self.to_dict(include_signatures=False)
        return canonicalize_dict(d)


class KeyRotationManager:
    """Manages dual-signed cryptographic key rotation."""

    def rotate_keys(
        self,
        old_signer: TrustedSigningKeyProvider,
        new_signer: TrustedSigningKeyProvider,
        previous_root_hash: str,
        new_root_hash: str,
        rotation_sequence: int,
    ) -> KeyRotationRecord:
        record = KeyRotationRecord(
            rotation_id=str(uuid.uuid4()),
            previous_key_id=old_signer.key_id,
            new_key_id=new_signer.key_id,
            previous_root_hash=previous_root_hash,
            new_root_hash=new_root_hash,
            rotation_sequence=rotation_sequence,
        )
        cb = record.canonical_bytes()
        record.signature_by_previous_key = old_signer.sign(cb)
        record.signature_by_new_key = new_signer.sign(cb)
        return record

    def verify_rotation(
        self,
        record: KeyRotationRecord,
        key_registry: TrustedKeyRegistry,
    ) -> Tuple[bool, List[str]]:
        errors: List[str] = []

        if not record.signature_by_previous_key or not record.signature_by_new_key:
            errors.append("KEY_ROTATION_INVALID: Dual signatures required.")
            return False, errors

        cb = record.canonical_bytes()

        # Check signature 1: Previous Key
        if not key_registry.is_key_trusted(record.previous_key_id):
            errors.append(f"KEY_ROTATION_INVALID: Previous key '{record.previous_key_id}' not in registry.")
            return False, errors

        sig1_valid = key_registry.verify_signature(
            record.previous_key_id, cb, record.signature_by_previous_key
        )
        if not sig1_valid:
            errors.append("KEY_ROTATION_INVALID: Previous key signature verification failed.")

        # Check signature 2: New Key
        if not key_registry.is_key_trusted(record.new_key_id):
            errors.append(f"KEY_ROTATION_INVALID: New key '{record.new_key_id}' not in registry.")
            return False, errors

        sig2_valid = key_registry.verify_signature(
            record.new_key_id, cb, record.signature_by_new_key
        )
        if not sig2_valid:
            errors.append("KEY_ROTATION_INVALID: New key signature verification failed.")

        return len(errors) == 0, errors


@dataclass
class ExternalPublicationProof:
    publication_id: str
    checkpoint_id: str
    ledger_root_hash: str
    external_sequence: int
    published_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    provider_id: str = "EXTERNAL_SIMULATION_PROVIDER"
    proof_type: str = "SIGNED_CHECKPOINT_COMMITMENT"
    proof_payload: Dict[str, Any] = field(default_factory=dict)
    trust_root_fingerprint: str = ""
    ledger_id: str = ""
    genesis_hash: str = ""
    publication_sequence: int = 0
    trust_root_id: str = ""
    key_id: str = ""
    external_log_id: str = ""
    authority_id: str = "TRANSPARENCY_LOG_AUTHORITY"
    signature: Optional[str] = None

    def to_dict(self, include_signature: bool = True) -> Dict[str, Any]:
        return {
            "publication_id": self.publication_id,
            "checkpoint_id": self.checkpoint_id,
            "ledger_id": self.ledger_id,
            "ledger_root_hash": self.ledger_root_hash,
            "genesis_hash": self.genesis_hash,
            "external_sequence": self.external_sequence,
            "publication_sequence": self.publication_sequence,
            "published_at": self.published_at,
            "provider_id": self.provider_id,
            "proof_type": self.proof_type,
            "proof_payload": self.proof_payload,
            "trust_root_fingerprint": self.trust_root_fingerprint,
            "trust_root_id": self.trust_root_id,
            "key_id": self.key_id,
            "external_log_id": self.external_log_id,
            "authority_id": self.authority_id,
            "signature": self.signature if include_signature else None,
        }

    def canonical_bytes(self) -> bytes:
        d = self.to_dict(include_signature=False)
        return canonicalize_dict(d)


class ExternalCheckpointPublisher:
    """Manages immutable publication of checkpoints to external stores."""

    def __init__(self, store_dir: str, signing_key: TrustedSigningKeyProvider):
        self.store_dir = store_dir
        os.makedirs(self.store_dir, exist_ok=True)
        self.signing_key = signing_key
        self.pub_info = signing_key.get_public_key_info()

    def publish(self, checkpoint: LedgerCheckpoint) -> ExternalPublicationProof:
        ckpt_file = os.path.join(self.store_dir, f"{checkpoint.checkpoint_id}.json")
        if os.path.exists(ckpt_file):
            with open(ckpt_file, "r", encoding="utf-8") as f:
                existing = json.load(f)
            if existing.get("ledger_root_hash") != checkpoint.ledger_root_hash:
                raise ExternalAnchorMutationError("Immutable external checkpoint cannot be overwritten with conflicting root.")

        proof = ExternalPublicationProof(
            publication_id=str(uuid.uuid4()),
            checkpoint_id=checkpoint.checkpoint_id,
            ledger_id=checkpoint.ledger_id,
            ledger_root_hash=checkpoint.ledger_root_hash,
            genesis_hash=checkpoint.genesis_hash,
            external_sequence=checkpoint.last_sequence_id,
            publication_sequence=checkpoint.last_sequence_id,
            trust_root_fingerprint=self.pub_info.fingerprint,
            key_id=self.pub_info.key_id,
        )
        cb = proof.canonical_bytes()
        sig = self.signing_key.sign(cb)
        proof.signature = sig

        with open(ckpt_file, "w", encoding="utf-8") as f:
            json.dump(checkpoint.to_dict(), f, indent=2)

        proof_file = os.path.join(self.store_dir, f"{checkpoint.checkpoint_id}.proof.json")
        with open(proof_file, "w", encoding="utf-8") as f:
            json.dump(proof.to_dict(), f, indent=2)

        return proof

    def resolve(self, checkpoint_id: str) -> Optional[ExternalPublicationProof]:
        proof_file = os.path.join(self.store_dir, f"{checkpoint_id}.proof.json")
        if not os.path.exists(proof_file):
            return None
        with open(proof_file, "r", encoding="utf-8") as f:
            data = json.load(f)
        return ExternalPublicationProof(
            publication_id=data["publication_id"],
            checkpoint_id=data["checkpoint_id"],
            ledger_id=data.get("ledger_id", ""),
            ledger_root_hash=data["ledger_root_hash"],
            genesis_hash=data.get("genesis_hash", ""),
            external_sequence=data["external_sequence"],
            publication_sequence=data.get("publication_sequence", 0),
            published_at=data.get("published_at", ""),
            provider_id=data.get("provider_id", "EXTERNAL_SIMULATION_PROVIDER"),
            proof_type=data.get("proof_type", "SIGNED_CHECKPOINT_COMMITMENT"),
            proof_payload=data.get("proof_payload", {}),
            trust_root_fingerprint=data.get("trust_root_fingerprint", ""),
            trust_root_id=data.get("trust_root_id", ""),
            key_id=data.get("key_id", ""),
            external_log_id=data.get("external_log_id", ""),
            authority_id=data.get("authority_id", "TRANSPARENCY_LOG_AUTHORITY"),
            signature=data.get("signature"),
        )

    def verify_publication(
        self,
        proof: ExternalPublicationProof,
        checkpoint: LedgerCheckpoint,
        key_registry: TrustedKeyRegistry,
    ) -> Tuple[bool, List[str]]:
        errors: List[str] = []
        if proof.checkpoint_id != checkpoint.checkpoint_id:
            errors.append(f"EXTERNAL_PROOF_MISMATCH: Proof checkpoint_id '{proof.checkpoint_id}' != '{checkpoint.checkpoint_id}'.")
        if proof.ledger_root_hash != checkpoint.ledger_root_hash:
            errors.append(f"EXTERNAL_PROOF_MISMATCH: Proof root '{proof.ledger_root_hash}' != checkpoint root '{checkpoint.ledger_root_hash}'.")
        if proof.external_sequence != checkpoint.last_sequence_id:
            errors.append(f"EXTERNAL_PROOF_MISMATCH: Proof sequence {proof.external_sequence} != checkpoint sequence {checkpoint.last_sequence_id}.")

        if not proof.signature:
            errors.append("EXTERNAL_PROOF_INVALID: Proof missing signature.")
            return False, errors

        cb = proof.canonical_bytes()
        key_id = proof.key_id or checkpoint.key_id
        valid = key_registry.verify_signature(key_id, cb, proof.signature)
        if not valid:
            errors.append("EXTERNAL_PROOF_INVALID: Proof signature verification failed.")

        return len(errors) == 0, errors


class ImmutableAnchorStore:
    """
    WORM / Write-Once Read-Many Store Abstraction.
    Rejects update, overwrite, and delete operations.
    """

    def __init__(self, base_dir: str, mode: str = "APPEND_ONLY"):
        self.base_dir = base_dir
        os.makedirs(self.base_dir, exist_ok=True)
        self.mode = mode

    def put_once(self, key: str, data: bytes) -> str:
        target = os.path.join(self.base_dir, key)
        if os.path.exists(target):
            raise ExternalAnchorMutationError(f"WORM store mutation rejected for key '{key}'.")
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "wb") as f:
            f.write(data)
        return target

    def get(self, key: str) -> Optional[bytes]:
        target = os.path.join(self.base_dir, key)
        if not os.path.exists(target):
            return None
        with open(target, "rb") as f:
            return f.read()

    def exists(self, key: str) -> bool:
        return os.path.exists(os.path.join(self.base_dir, key))

    def delete(self, key: str):
        target = os.path.join(self.base_dir, key)
        if os.path.exists(target):
            raise ExternalWORMViolationError(f"WORM store deletion rejected for key '{key}'.")


class ExternalWORMStore:
    """
    Production WORM Adapter Interface for Real External Immutable Storage.
    Differentiates LOCAL_SIMULATION from REAL_EXTERNAL_WORM.
    In PRODUCTION mode, fails closed if no real cloud/hardware WORM backend is connected.
    """

    def __init__(
        self,
        base_dir: str = "",
        mode: str = "LOCAL_SIMULATION",
        worm_url: Optional[str] = None,
    ):
        self.base_dir = base_dir
        self.mode = mode.upper()
        self.worm_url = worm_url or os.getenv("FACTORY_EXTERNAL_WORM_URL")
        if self.base_dir:
            os.makedirs(self.base_dir, exist_ok=True)

    def put_immutable(self, key: str, data: bytes) -> str:
        if self.mode == "PRODUCTION" and not self.worm_url:
            raise ExternalWORMUnavailableError(
                "EXTERNAL_WORM_UNAVAILABLE: Real external cloud/hardware WORM backend (e.g. AWS S3 Object Lock / GCP Bucket Lock) not configured in production mode."
            )

        if not self.base_dir:
            raise ExternalWORMUnavailableError("EXTERNAL_WORM_UNAVAILABLE: Unconfigured base directory for simulation store.")

        target = os.path.join(self.base_dir, key)
        if os.path.exists(target):
            raise ExternalAnchorMutationError(f"WORM store mutation rejected for key '{key}'.")
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "wb") as f:
            f.write(data)
        return target

    def put_once(self, key: str, data: bytes) -> str:
        return self.put_immutable(key, data)

    def get(self, key: str) -> Optional[bytes]:
        if not self.base_dir:
            return None
        target = os.path.join(self.base_dir, key)
        if not os.path.exists(target):
            return None
        with open(target, "rb") as f:
            return f.read()

    def exists(self, key: str) -> bool:
        if not self.base_dir:
            return False
        return os.path.exists(os.path.join(self.base_dir, key))

    def verify_object_integrity(self, key: str, expected_sha256: str) -> bool:
        data = self.get(key)
        if data is None:
            return False
        return hashlib.sha256(data).hexdigest() == expected_sha256

    def delete(self, key: str):
        raise ExternalWORMViolationError(f"WORM store deletion rejected for key '{key}'. Immutable stores prohibit deletion.")


class RemoteJWKSTrustRootProvider(ExternalTrustRootProvider):
    """
    Production-grade Network Trust Root Provider.
    Queries remote HTTP/HTTPS endpoints for external trust root and public keys.
    Enforces pinning, max response limits, HTTPS in production, and fail-closed security policies.
    """

    def __init__(
        self,
        http_url: str,
        timeout_seconds: float = 5.0,
        mode: str = "PRODUCTION",
        pinned_trust_root_id: Optional[str] = None,
        pinned_key_id: Optional[str] = None,
        pinned_fingerprint: Optional[str] = None,
        expected_authority_id: Optional[str] = None,
        max_bytes: int = 1048576,  # 1 MB
    ):
        self.http_url = http_url.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self.mode = mode.upper()
        self.pinned_trust_root_id = pinned_trust_root_id or os.getenv("FACTORY_EXTERNAL_TRUST_ROOT_ID")
        self.pinned_key_id = pinned_key_id or os.getenv("FACTORY_EXTERNAL_TRUST_KEY_ID")
        self.pinned_fingerprint = pinned_fingerprint or os.getenv("FACTORY_EXTERNAL_TRUST_FINGERPRINT")
        self.expected_authority_id = expected_authority_id
        self.max_bytes = max_bytes
        self.key_registry = TrustedKeyRegistry()

        self._validate_security_policy(self.http_url)

    def _validate_security_policy(self, url: str):
        if self.mode == "PRODUCTION":
            if url.startswith("http://"):
                raise HTTPSRequiredError(f"HTTPS_REQUIRED: Production external trust provider URL '{url}' must use HTTPS protocol.")
            lower_url = url.lower()
            if any(h in lower_url for h in ["127.0.0.1", "localhost", "::1", "0.0.0.0"]):
                raise HTTPSRequiredError(f"PRODUCTION_MODE_REFUSES_LOCALHOST: Production mode refuses local/loopback endpoint '{url}'. Set mode='DEVELOPMENT_SIMULATION' for local testing.")

    def _http_get_json(self, url: str) -> Dict[str, Any]:
        req = urllib.request.Request(url, headers={"User-Agent": "UniversalFactory-EvidenceVerifier/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout_seconds) as resp:
                if resp.status != 200:
                    raise TrustRootUnavailableError(f"EXTERNAL_TRUST_UNAVAILABLE: HTTP {resp.status} from '{url}'.")

                content = resp.read(self.max_bytes + 1)
                if len(content) > self.max_bytes:
                    raise TrustRootInvalidError(f"TRUST_ROOT_INVALID: Response payload from '{url}' exceeds max allowed limit of {self.max_bytes} bytes.")

                return json.loads(content.decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as e:
            if isinstance(e, (HTTPSRequiredError, TrustRootInvalidError, TrustRootUnavailableError)):
                raise
            raise TrustRootUnavailableError(f"EXTERNAL_TRUST_UNAVAILABLE: Cannot resolve remote trust endpoint '{url}': {e}") from e

    def resolve_trust_root(self) -> ExternalTrustRoot:
        url = f"{self.http_url}/trust_root.json"
        data = self._http_get_json(url)

        root = ExternalTrustRoot(
            trust_root_id=data["trust_root_id"],
            root_version=data.get("root_version", "1.0.0"),
            active_key_id=data["active_key_id"],
            public_key_fingerprint=data["public_key_fingerprint"],
            algorithm=data.get("algorithm", "rsa-1024-sha256"),
            issued_at=data.get("issued_at", ""),
            expires_at=data.get("expires_at", "2099-12-31T23:59:59Z"),
            previous_root_hash=data.get("previous_root_hash"),
            root_sequence=data.get("root_sequence", 0),
            provenance=data.get("provenance", {"trust_level": "REAL_REMOTE_AUTHORITY"}),
            signature=data.get("signature"),
            authority_id=data.get("authority_id", "REMOTE_JWKS_AUTHORITY"),
            provider_type=data.get("provider_type", "REMOTE_EXTERNAL"),
            public_key=data.get("public_key"),
        )

        if not root.is_valid_at():
            raise TrustRootInvalidError(f"TRUST_ROOT_INVALID: External trust root ID '{root.trust_root_id}' has expired.")

        # Pinning and Authority Validation
        if self.pinned_trust_root_id and root.trust_root_id != self.pinned_trust_root_id:
            raise TrustRootIdMismatchError(f"TRUST_ROOT_ID_MISMATCH: Resolved trust root ID '{root.trust_root_id}' != pinned '{self.pinned_trust_root_id}'.")

        if self.pinned_key_id and root.active_key_id != self.pinned_key_id:
            raise TrustRootKeyMismatchError(f"TRUST_ROOT_KEY_MISMATCH: Resolved active key ID '{root.active_key_id}' != pinned '{self.pinned_key_id}'.")

        if self.pinned_fingerprint and root.public_key_fingerprint != self.pinned_fingerprint:
            raise TrustRootFingerprintMismatchError(f"TRUST_ROOT_FINGERPRINT_MISMATCH: Resolved fingerprint '{root.public_key_fingerprint}' != pinned '{self.pinned_fingerprint}'.")

        if self.expected_authority_id and root.authority_id != self.expected_authority_id:
            raise TrustRootInvalidError(f"AUTHORITY_IDENTITY_MISMATCH: Resolved authority ID '{root.authority_id}' != expected '{self.expected_authority_id}'.")

        return root

    def resolve_key(self, key_id: str) -> Optional[PublicKeyInfo]:
        url = f"{self.http_url}/keys/{key_id}.json"
        try:
            k = self._http_get_json(url)
            pub_info = PublicKeyInfo(
                key_id=k["key_id"],
                algorithm=k.get("algorithm", "rsa-1024-sha256"),
                public_exponent=k["public_exponent"],
                modulus=k["modulus"],
                fingerprint=k["fingerprint"],
                provenance=k.get("provenance", "REMOTE_JWKS_AUTHORITY"),
            )
            self.key_registry.register_public_key(pub_info)
            return pub_info
        except Exception:
            return None

    def verify_trust_root(self, trust_root: ExternalTrustRoot) -> Tuple[bool, List[str]]:
        errors: List[str] = []
        if not trust_root.signature:
            errors.append("EXTERNAL_TRUST_INVALID: Missing remote trust root signature.")
            return False, errors

        pub_info = self.resolve_key(trust_root.active_key_id)
        if not pub_info:
            errors.append(f"TRUST_ROOT_KEY_MISMATCH: Key '{trust_root.active_key_id}' not found in remote provider.")
            return False, errors

        if pub_info.fingerprint != trust_root.public_key_fingerprint:
            errors.append(f"TRUST_ROOT_FINGERPRINT_MISMATCH: Remote key fingerprint '{pub_info.fingerprint}' != trust root '{trust_root.public_key_fingerprint}'.")
            return False, errors

        cb = trust_root.canonical_bytes()
        valid = self.key_registry.verify_signature(trust_root.active_key_id, cb, trust_root.signature)
        if not valid:
            errors.append("EXTERNAL_TRUST_INVALID: Remote trust root signature verification failed.")

        return len(errors) == 0, errors

    def get_root_version(self) -> str:
        return self.resolve_trust_root().root_version

    def get_root_sequence(self) -> int:
        return self.resolve_trust_root().root_sequence


class RemoteTransparencyLogPublisher:
    """
    Production Transparency Log / Rekor Publisher.
    Publishes checkpoint commitments to a remote HTTP/HTTPS transparency log endpoint.
    Verifies remote receipt signature over canonical bytes.
    """

    def __init__(
        self,
        log_service_url: str,
        timeout_seconds: float = 5.0,
        mode: str = "PRODUCTION",
        max_bytes: int = 1048576,
    ):
        self.log_service_url = log_service_url.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self.mode = mode.upper()
        self.max_bytes = max_bytes

        if self.mode == "PRODUCTION":
            if self.log_service_url.startswith("http://"):
                raise HTTPSRequiredError(f"HTTPS_REQUIRED: Production transparency log URL '{self.log_service_url}' must use HTTPS.")
            lower = self.log_service_url.lower()
            if any(h in lower for h in ["127.0.0.1", "localhost", "::1", "0.0.0.0"]):
                raise HTTPSRequiredError(f"PRODUCTION_MODE_REFUSES_LOCALHOST: Production transparency log refuses local/loopback endpoint '{self.log_service_url}'.")

    def publish(self, checkpoint: LedgerCheckpoint) -> ExternalPublicationProof:
        url = f"{self.log_service_url}/entries"
        payload = checkpoint.to_dict()
        req_data = json.dumps(payload).encode("utf-8")

        req = urllib.request.Request(
            url,
            data=req_data,
            headers={"Content-Type": "application/json", "User-Agent": "UniversalFactory-TransparencyPublisher/1.0"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout_seconds) as resp:
                if resp.status not in (200, 201):
                    raise ExternalTrustUnavailableError(f"EXTERNAL_TRUST_UNAVAILABLE: Transparency log returned {resp.status}")
                content = resp.read(self.max_bytes + 1)
                if len(content) > self.max_bytes:
                    raise ExternalTrustInvalidError("Transparency log response exceeds max size limit.")
                res = json.loads(content.decode("utf-8"))

            proof = ExternalPublicationProof(
                publication_id=res.get("publication_id", str(uuid.uuid4())),
                checkpoint_id=checkpoint.checkpoint_id,
                ledger_id=checkpoint.ledger_id,
                ledger_root_hash=checkpoint.ledger_root_hash,
                genesis_hash=checkpoint.genesis_hash,
                external_sequence=checkpoint.last_sequence_id,
                publication_sequence=res.get("publication_sequence", checkpoint.last_sequence_id),
                published_at=res.get("published_at", datetime.now(timezone.utc).isoformat()),
                provider_id=res.get("provider_id", "REMOTE_TRANSPARENCY_LOG"),
                proof_type=res.get("proof_type", "REMOTE_TRANSPARENCY_LOG_RECEIPT"),
                proof_payload=res.get("receipt_payload", {}),
                trust_root_fingerprint=res.get("trust_root_fingerprint", ""),
                trust_root_id=res.get("trust_root_id", ""),
                key_id=res.get("key_id", checkpoint.key_id),
                external_log_id=res.get("external_log_id", ""),
                authority_id=res.get("authority_id", "REMOTE_TRANSPARENCY_AUTHORITY"),
                signature=res.get("signature"),
            )
            return proof
        except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as e:
            if isinstance(e, (HTTPSRequiredError, ExternalTrustInvalidError, ExternalTrustUnavailableError)):
                raise
            raise ExternalTrustUnavailableError(f"EXTERNAL_TRUST_UNAVAILABLE: Cannot publish to transparency log: {e}") from e

    def resolve(self, checkpoint_id: str) -> Optional[ExternalPublicationProof]:
        url = f"{self.log_service_url}/entries/{checkpoint_id}"
        req = urllib.request.Request(url, headers={"User-Agent": "UniversalFactory-EvidenceVerifier/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout_seconds) as resp:
                if resp.status != 200:
                    return None
                data = json.loads(resp.read(self.max_bytes).decode("utf-8"))
            return ExternalPublicationProof(
                publication_id=data["publication_id"],
                checkpoint_id=data["checkpoint_id"],
                ledger_id=data.get("ledger_id", ""),
                ledger_root_hash=data["ledger_root_hash"],
                genesis_hash=data.get("genesis_hash", ""),
                external_sequence=data["external_sequence"],
                publication_sequence=data.get("publication_sequence", 0),
                published_at=data.get("published_at", ""),
                provider_id=data.get("provider_id", "REMOTE_TRANSPARENCY_LOG"),
                proof_type=data.get("proof_type", "REMOTE_TRANSPARENCY_LOG_RECEIPT"),
                proof_payload=data.get("proof_payload", {}),
                trust_root_fingerprint=data.get("trust_root_fingerprint", ""),
                trust_root_id=data.get("trust_root_id", ""),
                key_id=data.get("key_id", ""),
                external_log_id=data.get("external_log_id", ""),
                authority_id=data.get("authority_id", "REMOTE_TRANSPARENCY_AUTHORITY"),
                signature=data.get("signature"),
            )
        except Exception:
            return None

    def verify_publication(
        self,
        proof: ExternalPublicationProof,
        checkpoint: LedgerCheckpoint,
        key_registry: TrustedKeyRegistry,
    ) -> Tuple[bool, List[str]]:
        errors: List[str] = []
        if proof.checkpoint_id != checkpoint.checkpoint_id:
            errors.append(f"EXTERNAL_PROOF_MISMATCH: Proof checkpoint_id '{proof.checkpoint_id}' != '{checkpoint.checkpoint_id}'.")
        if proof.ledger_root_hash != checkpoint.ledger_root_hash:
            errors.append(f"EXTERNAL_PROOF_MISMATCH: Proof root '{proof.ledger_root_hash}' != checkpoint root '{checkpoint.ledger_root_hash}'.")
        if proof.external_sequence != checkpoint.last_sequence_id:
            errors.append(f"EXTERNAL_PROOF_MISMATCH: Proof sequence {proof.external_sequence} != checkpoint sequence {checkpoint.last_sequence_id}.")

        if not proof.signature:
            errors.append("EXTERNAL_PROOF_INVALID: Proof missing signature.")
            return False, errors

        cb = proof.canonical_bytes()
        key_id = proof.key_id or checkpoint.key_id
        valid = key_registry.verify_signature(key_id, cb, proof.signature)
        if not valid:
            errors.append("EXTERNAL_PROOF_INVALID: Proof signature verification failed.")

        return len(errors) == 0, errors


class ProductionExternalTrustRootProvider(ExternalTrustRootProvider):
    """
    Authoritative Production External Trust Provider Wrapper.
    Reuses RemoteJWKSTrustRootProvider if an HTTP URL is configured.
    If unconfigured or unreachable, fails closed with TrustRootUnavailableError.
    """

    def __init__(
        self,
        http_url: Optional[str] = None,
        timeout_seconds: Optional[float] = None,
        mode: Optional[str] = None,
    ):
        self.http_url = http_url or os.getenv("FACTORY_EXTERNAL_TRUST_URL")
        self.mode = mode or os.getenv("FACTORY_EXTERNAL_TRUST_MODE", "PRODUCTION")

        timeout_str = os.getenv("FACTORY_EXTERNAL_TRUST_TIMEOUT", "5.0")
        try:
            t_val = timeout_seconds if timeout_seconds is not None else float(timeout_str)
        except ValueError:
            t_val = 5.0
        self.timeout_seconds = t_val

        self._provider: Optional[RemoteJWKSTrustRootProvider] = None
        if self.http_url:
            self._provider = RemoteJWKSTrustRootProvider(
                http_url=self.http_url,
                timeout_seconds=self.timeout_seconds,
                mode=self.mode,
            )

    def resolve_trust_root(self) -> ExternalTrustRoot:
        if not self._provider:
            raise TrustRootUnavailableError("EXTERNAL_TRUST_UNAVAILABLE: Production external trust authority URL not configured in environment.")
        return self._provider.resolve_trust_root()

    def resolve_key(self, key_id: str) -> Optional[PublicKeyInfo]:
        if not self._provider:
            return None
        return self._provider.resolve_key(key_id)

    def verify_trust_root(self, trust_root: ExternalTrustRoot) -> Tuple[bool, List[str]]:
        if not self._provider:
            return False, ["EXTERNAL_TRUST_UNAVAILABLE: Production trust provider unconfigured."]
        return self._provider.verify_trust_root(trust_root)

    def get_root_version(self) -> str:
        if not self._provider:
            raise TrustRootUnavailableError("EXTERNAL_TRUST_UNAVAILABLE: Unconfigured provider.")
        return self._provider.get_root_version()

    def get_root_sequence(self) -> int:
        if not self._provider:
            raise TrustRootUnavailableError("EXTERNAL_TRUST_UNAVAILABLE: Unconfigured provider.")
        return self._provider.get_root_sequence()
