import pytest

from src.security.lockdown import LockdownConfig, LockdownManager
from src.security.vault import Vault, VaultConfig


class TestVault:
    @pytest.fixture
    async def vault(self):
        cfg = VaultConfig(key_iterations=2)
        v = Vault(cfg)
        await v.initialize()
        return v

    @pytest.mark.asyncio
    async def test_encrypt_decrypt(self, vault):
        plaintext = "secret message"
        encrypted = vault.encrypt(plaintext)
        decrypted = vault.decrypt(encrypted)
        assert decrypted == plaintext

    @pytest.mark.asyncio
    async def test_encrypt_decrypt_bytes(self, vault):
        data = b"binary data"
        encrypted = vault.encrypt(data)
        decrypted = vault.decrypt(encrypted)
        assert decrypted == "binary data"

    @pytest.mark.asyncio
    async def test_password_hashing_verify_true(self, vault):
        hashed = vault.hash_password("secure")
        assert vault.verify_password("secure", hashed) is True

    @pytest.mark.asyncio
    async def test_password_hashing_verify_false(self, vault):
        hashed = vault.hash_password("secure")
        assert vault.verify_password("wrong", hashed) is False

    @pytest.mark.asyncio
    async def test_vault_lock_unlock(self, vault):
        assert vault.is_locked is False
        vault.lock()
        assert vault.is_locked is True
        with pytest.raises(RuntimeError, match="Vault is locked"):
            vault.encrypt("test")

    @pytest.mark.asyncio
    async def test_token_signing(self, vault):
        data = "authenticated_data"
        sig = vault.sign_token(data)
        assert vault.verify_token(data, sig) is True
        assert vault.verify_token("tampered", sig) is False


class TestLockdown:
    @pytest.mark.asyncio
    async def test_lockdown_threshold(self):
        vault = Vault(VaultConfig())
        await vault.initialize()
        lm = LockdownManager(LockdownConfig(max_failures=3), vault)
        await lm.initialize()
        assert lm.is_locked is False
        assert lm.remaining_attempts == 3
        lm.record_failure()
        assert lm.is_locked is False
        lm.record_failure()
        assert lm.is_locked is False
        lm.record_failure()
        assert lm.is_locked is True
        assert lm.remaining_attempts == 0

    @pytest.mark.asyncio
    async def test_lockdown_password_recovery(self):
        vault = Vault(VaultConfig())
        await vault.initialize()
        lm = LockdownManager(LockdownConfig(password_recovery=True), vault)
        await lm.initialize()
        lm.record_failure()
        lm.record_failure()
        lm.record_failure()
        assert lm.is_locked is True
        result = lm.unlock_with_password("wrong_password")
        assert result is False
        assert lm.is_locked is True
