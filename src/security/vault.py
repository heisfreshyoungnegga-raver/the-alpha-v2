import base64
import hashlib
import hmac
import os
import time

from argon2 import PasswordHasher
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from pydantic import BaseModel


class VaultConfig(BaseModel):
    algorithm: str = "AES-256-GCM"
    key_iterations: int = 600000
    auto_lock_minutes: int = 15


class Vault:
    def __init__(self, config: VaultConfig) -> None:
        self._config = config
        self._key: bytes | None = None
        self._argon2 = PasswordHasher(
            time_cost=config.key_iterations,
            memory_cost=65536,
            parallelism=4,
            hash_len=32,
            salt_len=16,
        )
        self._locked = True
        self._last_access = 0.0
        self._ratchet_counter = 0

    async def initialize(self) -> None:
        master_key = os.urandom(32)
        self._key = hashlib.sha256(master_key).digest()
        self._locked = False
        self._last_access = time.time()

    def lock(self) -> None:
        self._key = None
        self._locked = True

    def unlock(self, master_key: bytes) -> bool:
        try:
            self._key = hashlib.sha256(master_key).digest()
            self._locked = False
            self._last_access = time.time()
            return True
        except Exception:
            return False

    @property
    def is_locked(self) -> bool:
        return self._locked or self._key is None

    def _check_lock(self) -> None:
        if self.is_locked:
            raise RuntimeError("Vault is locked")
        self._last_access = time.time()

    def encrypt(self, plaintext: str | bytes, aad: bytes | None = None) -> str:
        self._check_lock()
        if isinstance(plaintext, str):
            plaintext = plaintext.encode("utf-8")
        assert self._key is not None
        aesgcm = AESGCM(self._key)
        nonce = os.urandom(12)
        aad_bytes = aad if aad else self._get_default_aad()
        ciphertext = aesgcm.encrypt(nonce, plaintext, aad_bytes)
        combined = nonce + ciphertext
        self._ratchet_counter += 1
        return base64.b64encode(combined).decode("utf-8")

    def decrypt(self, encrypted: str, aad: bytes | None = None) -> str:
        self._check_lock()
        combined = base64.b64decode(encrypted)
        nonce = combined[:12]
        ciphertext = combined[12:]
        assert self._key is not None
        aesgcm = AESGCM(self._key)
        aad_bytes = aad if aad else self._get_default_aad()
        plaintext = aesgcm.decrypt(nonce, ciphertext, aad_bytes)
        return plaintext.decode("utf-8")

    def _get_default_aad(self) -> bytes:
        return b"THE_ALPHA_v2"

    def hash_password(self, password: str) -> str:
        return self._argon2.hash(password)

    def verify_password(self, password: str, hash_str: str) -> bool:
        try:
            return self._argon2.verify(hash_str, password)
        except Exception:
            return False

    def sign_token(self, data: str) -> str:
        self._check_lock()
        assert self._key is not None
        mac = hmac.new(self._key, data.encode("utf-8"), hashlib.sha256)
        return base64.b64encode(mac.digest()).decode("utf-8")

    def verify_token(self, data: str, signature: str) -> bool:
        self._check_lock()
        expected = self.sign_token(data)
        return hmac.compare_digest(expected, signature)

    def generate_key_material(self) -> bytes:
        return os.urandom(64)

    @property
    def ratchet_counter(self) -> int:
        return self._ratchet_counter

    def rotate_key(self, new_master: bytes) -> None:
        self._key = hashlib.sha256(new_master).digest()
        self._ratchet_counter = 0
        self._last_access = time.time()
