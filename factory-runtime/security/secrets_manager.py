import time
import uuid
from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from .encryption_manager import EncryptionManager

class SecretType(str, Enum):
    API_KEY = "API_KEY"
    DATABASE_CREDENTIAL = "DATABASE_CREDENTIAL"
    TOKEN = "TOKEN"
    CERTIFICATE = "CERTIFICATE"

@dataclass
class SecretRecord:
    secret_id: str
    name: str
    secret_type: SecretType
    encrypted_value: str
    created_at: float = field(default_factory=time.time)
    expires_at: Optional[float] = None
    access_count: int = 0

class SecretsManager:
    """
    Encrypted secret storage, rotation, expiration, and access tracking.
    """
    def __init__(self, encryption_manager: Optional[EncryptionManager] = None):
        self.encryption = encryption_manager or EncryptionManager()
        self._secrets: Dict[str, SecretRecord] = {}

    def store_secret(
        self,
        name: str,
        plain_value: str,
        secret_type: SecretType = SecretType.API_KEY,
        ttl_seconds: Optional[float] = None
    ) -> SecretRecord:
        sid = f"sec_{uuid.uuid4().hex[:8]}"
        enc_val = self.encryption.encrypt_string(plain_value)
        expires = (time.time() + ttl_seconds) if ttl_seconds else None

        rec = SecretRecord(
            secret_id=sid,
            name=name,
            secret_type=secret_type,
            encrypted_value=enc_val,
            expires_at=expires
        )
        self._secrets[sid] = rec
        return rec

    def get_secret(self, secret_id: str) -> Optional[str]:
        rec = self._secrets.get(secret_id)
        if not rec:
            return None
        if rec.expires_at and time.time() > rec.expires_at:
            return None

        rec.access_count += 1
        return self.encryption.decrypt_string(rec.encrypted_value)

    def rotate_secret(self, secret_id: str, new_plain_value: str) -> bool:
        rec = self._secrets.get(secret_id)
        if not rec:
            return False
        rec.encrypted_value = self.encryption.encrypt_string(new_plain_value)
        rec.created_at = time.time()
        return True
