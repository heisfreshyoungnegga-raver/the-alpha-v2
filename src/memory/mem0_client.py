from typing import Any


class Mem0Client:
    def __init__(self, enabled: bool = True) -> None:
        self._enabled = enabled
        self._memory: list[dict[str, Any]] = []

    async def initialize(self) -> None:
        try:
            import mem0  # type: ignore[import-not-found]

            self._client = mem0.Memory()
        except Exception:
            self._client = None

    async def add(self, data: dict[str, Any], user_id: str = "default") -> bool:
        if not self._enabled:
            return False
        entry = {"user_id": user_id, "data": data}
        self._memory.append(entry)
        return True

    async def search(
        self, query: str, user_id: str = "default", limit: int = 5
    ) -> list[dict[str, Any]]:
        if not self._enabled:
            return []
        query_lower = query.lower()
        results = []
        for entry in reversed(self._memory):
            if entry["user_id"] != user_id:
                continue
            entry_str = str(entry["data"]).lower()
            if query_lower in entry_str:
                results.append(entry["data"])
                if len(results) >= limit:
                    break
        return results

    async def get_all(self, user_id: str = "default") -> list[dict[str, Any]]:
        if not self._enabled:
            return []
        return [e["data"] for e in self._memory if e["user_id"] == user_id]

    async def delete_all(self, user_id: str = "default") -> bool:
        self._memory = [e for e in self._memory if e["user_id"] != user_id]
        return True

    async def delete(self, _memory_id: str) -> bool:
        return True

    @property
    def is_available(self) -> bool:
        return self._client is not None

    @property
    def memory_count(self) -> int:
        return len(self._memory)
