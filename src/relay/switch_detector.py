import time
from typing import Any


class SwitchDetector:
    def __init__(self, config: Any) -> None:
        self._config = config
        self._last_switch: float = 0.0
        self._switch_count = 0
        self._current_model = ""
        self._current_provider = ""

    async def should_switch(
        self,
        _current_model: str,
        _current_provider: str,
        _intent: str,
        _task_complexity: int,
        recent_errors: int,
    ) -> dict[str, Any] | None:
        if time.time() - self._last_switch < self._config.relay.switch_cooldown_seconds:
            return None
        if recent_errors > 2:
            return {
                "should_switch": True,
                "reason": f"Too many errors ({recent_errors})",
                "recommended": self._config.llm.fallback_model,
            }
        return None

    async def record_switch(
        self,
        session_id: str,
        from_model: str,
        to_model: str,
        from_provider: str,
        to_provider: str,
        reason: str,
        db: Any,
    ) -> None:
        self._last_switch = time.time()
        self._switch_count += 1
        self._current_model = to_model
        self._current_provider = to_provider

        await db.execute(
            "INSERT INTO relay_switch_log "
            "(session_id, from_model, to_model, from_provider, to_provider, reason) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (session_id, from_model, to_model, from_provider, to_provider, reason),
        )
        await db.commit()

    @property
    def switch_count(self) -> int:
        return self._switch_count

    @property
    def cooldown_remaining(self) -> float:
        elapsed = time.time() - self._last_switch
        return max(0.0, self._config.relay.switch_cooldown_seconds - elapsed)  # type: ignore[no-any-return]
