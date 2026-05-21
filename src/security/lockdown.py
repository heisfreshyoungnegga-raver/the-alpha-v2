import time
from typing import Any

from pydantic import BaseModel


class LockdownConfig(BaseModel):
    max_failures: int = 3
    lockout_duration_minutes: int = 30
    password_recovery: bool = True


class LockdownManager:
    def __init__(self, config: LockdownConfig, vault: Any) -> None:
        self._config = config
        self._vault = vault
        self._failure_count = 0
        self._is_locked = False
        self._locked_at: float | None = None
        self._recovery_password: str | None = None

    async def initialize(self) -> None:
        self._recovery_password = self._vault.generate_key_material().hex()[:16]

    def record_failure(self) -> bool:
        self._failure_count += 1
        if self._failure_count >= self._config.max_failures:
            self._is_locked = True
            self._locked_at = time.time()
            return True
        return False

    def reset_failures(self) -> None:
        self._failure_count = 0

    @property
    def is_locked(self) -> bool:
        if self._is_locked and self._locked_at:
            elapsed = time.time() - self._locked_at
            if elapsed >= self._config.lockout_duration_minutes * 60:
                self._is_locked = False
                self._locked_at = None
                self._failure_count = 0
        return self._is_locked

    @property
    def failure_count(self) -> int:
        return self._failure_count

    @property
    def remaining_attempts(self) -> int:
        return max(0, self._config.max_failures - self._failure_count)

    @property
    def lockout_remaining_seconds(self) -> int:
        if not self._is_locked or not self._locked_at:
            return 0
        elapsed = time.time() - self._locked_at
        remaining = (self._config.lockout_duration_minutes * 60) - elapsed
        return max(0, int(remaining))

    def unlock_with_password(self, password: str) -> bool:
        if not self._config.password_recovery:
            return False
        if password == self._recovery_password:
            self._is_locked = False
            self._locked_at = None
            self._failure_count = 0
            return True
        return False

    def get_state(self) -> dict[str, Any]:
        return {
            "is_locked": self.is_locked,
            "failure_count": self._failure_count,
            "remaining_attempts": self.remaining_attempts,
            "lockout_remaining_seconds": self.lockout_remaining_seconds,
        }
