import time
from typing import Any


class MessageInterceptor:
    def __init__(self, db: Any, vault: Any) -> None:
        self._db = db
        self._vault = vault

    async def intercept_message(
        self,
        session_id: str,
        role: str,
        content: str,
        model: str = "",
        latency_ms: int = 0,
        tokens: int = 0,
    ) -> dict[str, Any]:
        encrypted = self._vault.encrypt(content)

        cursor = await self._db.execute(
            "INSERT INTO relay_messages "
            "(session_id, role, content, encrypted, tokens, model, latency_ms) "
            "VALUES (?, ?, ?, 1, ?, ?, ?)",
            (session_id, role, encrypted, tokens, model, latency_ms),
        )
        await self._db.commit()

        return {
            "id": cursor.lastrowid,
            "session_id": session_id,
            "role": role,
            "encrypted": True,
            "created_at": time.time(),
        }

    async def save_message(
        self,
        session_id: str,
        role: str,
        content: str,
        model: str = "",
        latency_ms: int = 0,
        tokens: int = 0,
    ) -> None:
        await self.intercept_message(session_id, role, content, model, latency_ms, tokens)
