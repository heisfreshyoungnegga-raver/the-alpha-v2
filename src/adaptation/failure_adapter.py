import hashlib
from typing import Any


class FailureAdapter:
    def __init__(self, db: Any) -> None:
        self._db = db

    async def record_failure(self, task_type: str, _command: str, error: str) -> dict[str, Any]:
        pattern = f"{task_type}:{error}"
        pattern_hash = hashlib.sha256(pattern.encode()).hexdigest()[:16]

        existing = await self._db.fetchone(
            "SELECT id, frequency FROM failure_patterns WHERE pattern_hash=?",
            (pattern_hash,),
        )
        if existing:
            await self._db.execute(
                "UPDATE failure_patterns SET frequency=frequency+1, last_seen_at=datetime('now') WHERE id=?",  # noqa: E501
                (existing["id"],),
            )
        else:
            await self._db.execute(
                "INSERT INTO failure_patterns (pattern_hash, pattern) VALUES (?, ?)",
                (pattern_hash, pattern),
            )
        await self._db.commit()
        return {"hash": pattern_hash, "pattern": pattern, "known": existing is not None}

    async def check_known_failure(self, task_type: str, _command: str) -> dict[str, Any] | None:
        patterns = await self._db.fetchall(
            "SELECT * FROM failure_patterns WHERE frequency > 1 ORDER BY frequency DESC LIMIT 10",
        )
        for p in patterns:
            if task_type in p["pattern"]:
                return p  # type: ignore[no-any-return]
        return None

    async def get_frequent_failures(self, min_frequency: int = 3) -> list[dict[str, Any]]:
        return await self._db.fetchall(  # type: ignore[no-any-return]
            "SELECT * FROM failure_patterns WHERE frequency >= ? ORDER BY frequency DESC LIMIT 20",
            (min_frequency,),
        )

    async def clear_failures(self) -> None:
        await self._db.execute("DELETE FROM failure_patterns")
        await self._db.commit()
