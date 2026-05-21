import time
from typing import Any


class CircuitBreaker:
    def __init__(self, threshold: int = 5, reset_seconds: int = 60) -> None:
        self._threshold = threshold
        self._reset_seconds = reset_seconds
        self._failures = 0
        self._last_failure: float = 0.0
        self._state = "closed"

    def record_success(self) -> None:
        self._failures = 0
        self._state = "closed"

    def record_failure(self) -> None:
        self._failures += 1
        self._last_failure = time.time()
        if self._failures >= self._threshold:
            self._state = "open"

    @property
    def is_open(self) -> bool:
        if self._state == "open":
            if time.time() - self._last_failure > self._reset_seconds:
                self._state = "half-open"
                return False
            return True
        return False

    @property
    def state(self) -> str:
        return self._state


class StateExtractor:
    def __init__(self, config: Any, db: Any, vault: Any) -> None:
        self._config = config
        self._db = db
        self._vault = vault
        self._breaker = CircuitBreaker(
            threshold=config.relay.circuit_breaker_threshold,
            reset_seconds=config.relay.circuit_breaker_reset_seconds,
        )

    async def extract_state(self, session_id: str) -> dict[str, Any]:
        if self._breaker.is_open:
            return {"error": "Circuit breaker open", "state": "degraded"}

        try:
            messages = await self._db.fetchall(
                "SELECT role, content, created_at, latency_ms FROM relay_messages "
                "WHERE session_id=? ORDER BY id DESC LIMIT ?",
                (session_id, self._config.relay.context_window),
            )
            session = await self._db.fetchone(
                "SELECT * FROM relay_sessions WHERE session_id=?",
                (session_id,),
            )
            self._breaker.record_success()
            return {
                "session": session,
                "recent_messages": messages,
                "message_count": len(messages),
                "state": "healthy",
            }
        except Exception:
            self._breaker.record_failure()
            raise

    async def get_session_summary(self, session_id: str) -> dict[str, Any] | None:
        return await self._db.fetchone(  # type: ignore[no-any-return]
            "SELECT * FROM relay_session_summaries WHERE session_id=?",
            (session_id,),
        )
