import time
from collections import defaultdict
from typing import Any

from pydantic import BaseModel


class RateLimitConfig(BaseModel):
    max_commands_per_minute: int = 30
    max_commands_per_hour: int = 200


class RateLimiter:
    def __init__(self, config: RateLimitConfig) -> None:
        self._config = config
        self._minute_windows: dict[str, list[float]] = defaultdict(list)
        self._hour_windows: dict[str, list[float]] = defaultdict(list)

    def check(self, key: str) -> bool:
        now = time.time()

        minute_window = self._minute_windows[key]
        minute_window[:] = [t for t in minute_window if now - t < 60]
        if len(minute_window) >= self._config.max_commands_per_minute:
            return False

        hour_window = self._hour_windows[key]
        hour_window[:] = [t for t in hour_window if now - t < 3600]
        if len(hour_window) >= self._config.max_commands_per_hour:
            return False

        minute_window.append(now)
        hour_window.append(now)
        return True

    def remaining(self, key: str) -> dict[str, Any]:
        now = time.time()
        minute_window = [t for t in self._minute_windows[key] if now - t < 60]
        hour_window = [t for t in self._hour_windows[key] if now - t < 3600]
        return {
            "remaining_minute": self._config.max_commands_per_minute - len(minute_window),
            "remaining_hour": self._config.max_commands_per_hour - len(hour_window),
        }

    def reset(self, key: str) -> None:
        self._minute_windows[key] = []
        self._hour_windows[key] = []

    def reset_all(self) -> None:
        self._minute_windows.clear()
        self._hour_windows.clear()
