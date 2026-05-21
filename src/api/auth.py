import hashlib
import time
from typing import Any


class APIAuth:
    def __init__(self, config: Any) -> None:
        self._token = config.api.auth_token or ""
        self._tokens: dict[str, float] = {}

    def validate_token(self, token: str) -> bool:
        if not self._token and not self._tokens:
            return True
        if self._token and token == self._token:
            return True
        return token in self._tokens

    def create_token(self, user_id: str) -> str:
        raw = f"{user_id}:{time.time()}:{hashlib.sha256(user_id.encode()).hexdigest()[:8]}"
        token = hashlib.sha256(raw.encode()).hexdigest()
        self._tokens[token] = time.time()
        return token

    def revoke_token(self, token: str) -> None:
        self._tokens.pop(token, None)

    def cleanup_expired(self, max_age_hours: int = 24) -> None:
        now = time.time()
        cutoff = now - (max_age_hours * 3600)
        self._tokens = {k: v for k, v in self._tokens.items() if v > cutoff}
