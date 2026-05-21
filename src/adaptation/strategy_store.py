import contextlib
from typing import Any


class StrategyStore:
    def __init__(self, db: Any) -> None:
        self._db = db

    async def save_strategy(self, task_type: str, strategy: str) -> int:
        existing = await self._db.fetchone(
            "SELECT id, total_attempts, successful_attempts FROM strategy_memory "
            "WHERE task_type=? AND strategy=?",
            (task_type, strategy),
        )
        if existing:
            return existing["id"]  # type: ignore[no-any-return]

        cursor = await self._db.execute(
            "INSERT INTO strategy_memory (task_type, strategy) VALUES (?, ?)",
            (task_type, strategy),
        )
        await self._db.commit()
        return cursor.lastrowid or 0

    async def record_attempt(self, strategy_id: int, success: bool) -> None:
        if success:
            await self._db.execute(
                "UPDATE strategy_memory SET total_attempts=total_attempts+1, "
                "successful_attempts=successful_attempts+1, "
                "success_rate=CAST(successful_attempts AS REAL)/CAST(total_attempts+1 AS REAL), "
                "last_used_at=datetime('now') WHERE id=?",
                (strategy_id,),
            )
        else:
            await self._db.execute(
                "UPDATE strategy_memory SET total_attempts=total_attempts+1, "
                "success_rate=CAST(successful_attempts AS REAL)/CAST(total_attempts+1 AS REAL), "
                "last_used_at=datetime('now') WHERE id=?",
                (strategy_id,),
            )
        await self._db.commit()

    async def get_best_strategy(self, task_type: str) -> dict[str, Any] | None:
        return await self._db.fetchone(  # type: ignore[no-any-return]
            "SELECT * FROM strategy_memory WHERE task_type=? "
            "ORDER BY success_rate DESC, total_attempts DESC LIMIT 1",
            (task_type,),
        )

    async def list_strategies(
        self, task_type: str | None = None, limit: int = 20
    ) -> list[dict[str, Any]]:
        if task_type:
            return await self._db.fetchall(  # type: ignore[no-any-return]
                "SELECT * FROM strategy_memory WHERE task_type=? "
                "ORDER BY success_rate DESC LIMIT ?",
                (task_type, limit),
            )
        return await self._db.fetchall(  # type: ignore[no-any-return]
            "SELECT * FROM strategy_memory ORDER BY success_rate DESC LIMIT ?",
            (limit,),
        )

    async def search_strategies(self, query: str) -> list[dict[str, Any]]:
        with contextlib.suppress(Exception):
            await self._db.execute(
                "CREATE VIRTUAL TABLE IF NOT EXISTS strategy_fts USING fts5(task_type, strategy)"
            )
        with contextlib.suppress(Exception):
            await self._db.execute(
                "INSERT OR IGNORE INTO strategy_fts SELECT task_type, strategy FROM strategy_memory"
            )
            await self._db.commit()
        return await self._db.fetchall(  # type: ignore[no-any-return]
            "SELECT sm.* FROM strategy_memory sm "
            "JOIN strategy_fts fts ON sm.rowid = fts.rowid "
            "WHERE strategy_fts MATCH ? ORDER BY sm.success_rate DESC LIMIT 10",
            (query,),
        )
