import time
from collections import deque
from typing import Any


class ContextBuilder:
    def __init__(self, max_window: int = 20) -> None:
        self._messages: deque[dict[str, Any]] = deque(maxlen=max_window)
        self._system_prompt: str = ""
        self._metadata: dict[str, Any] = {}

    def set_system_prompt(self, prompt: str) -> None:
        self._system_prompt = prompt

    def add_message(self, role: str, content: str, **kwargs: Any) -> None:
        self._messages.append(
            {
                "role": role,
                "content": content,
                "timestamp": time.time(),
                **kwargs,
            }
        )

    def get_context(self, include_system: bool = True) -> list[dict[str, Any]]:
        messages = []
        if include_system and self._system_prompt:
            messages.append({"role": "system", "content": self._system_prompt})
        for msg in self._messages:
            entry = {"role": msg["role"], "content": msg["content"]}
            messages.append(entry)
        return messages

    def get_recent(self, n: int = 5) -> list[dict[str, Any]]:
        return list(self._messages)[-n:]

    def clear(self) -> None:
        self._messages.clear()

    def count_tokens(self) -> int:
        total = 0
        for msg in self._messages:
            total += len(msg["content"].split())
        return total

    def set_metadata(self, key: str, value: Any) -> None:
        self._metadata[key] = value

    def get_metadata(self, key: str, default: Any = None) -> Any:
        return self._metadata.get(key, default)

    @property
    def message_count(self) -> int:
        return len(self._messages)

    @property
    def system_prompt(self) -> str:
        return self._system_prompt
