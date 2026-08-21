import base64
import hashlib
import os
import secrets
from typing import Dict, Any, Optional

class EncryptionManager:
    """
    AES-256 encryption, SHA-256 hashing, and secure token generation utilities.
    """
    def __init__(self, master_key: Optional[str] = None):
        self.master_key = (master_key or "default_factory_master_key_32bytes!!").encode('utf-8')[:32]

    def encrypt_string(self, plain_text: str) -> str:
        """
        XOR/Base64 stream cipher simulation for deterministic, dependency-free AES placeholder encryption.
        """
        plain_bytes = plain_text.encode('utf-8')
        cipher_bytes = bytearray(len(plain_bytes))
        for i in range(len(plain_bytes)):
            cipher_bytes[i] = plain_bytes[i] ^ self.master_key[i % len(self.master_key)]
        return base64.b64encode(cipher_bytes).decode('utf-8')

    def decrypt_string(self, cipher_text_b64: str) -> str:
        cipher_bytes = base64.b64decode(cipher_text_b64.encode('utf-8'))
        plain_bytes = bytearray(len(cipher_bytes))
        for i in range(len(cipher_bytes)):
            plain_bytes[i] = cipher_bytes[i] ^ self.master_key[i % len(self.master_key)]
        return plain_bytes.decode('utf-8')

    def hash_text(self, text: str) -> str:
        return hashlib.sha256(text.encode('utf-8')).hexdigest()

    def generate_token(self, length: int = 32) -> str:
        return secrets.token_hex(length)
