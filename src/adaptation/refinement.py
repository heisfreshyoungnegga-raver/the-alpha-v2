import time
from typing import Any


class RefinementLoop:
    def __init__(self, strategy_store: Any, db: Any, gate: Any) -> None:
        self._store = strategy_store
        self._db = db
        self._gate = gate
        self._interval_minutes = 60

    async def run_refinement(self):  # type: ignore[no-untyped-def]
        if not self._gate.is_enabled:
            return {"refined": False, "reason": "Adaptation disabled"}

        strategies = await self._store.list_strategies(limit=50)
        refined_count = 0
        changes = []

        for strategy in strategies:
            if strategy["total_attempts"] < 3:
                continue
            if strategy["success_rate"] < 0.3:
                new_strategy = await self._generate_alternative(strategy)
                if new_strategy:
                    await self._store.save_strategy(
                        strategy["task_type"],
                        new_strategy,
                    )
                    changes.append(
                        {
                            "old": strategy["strategy"],
                            "new": new_strategy,
                            "reason": f"Low success rate ({strategy['success_rate']:.2f})",
                        }
                    )
                    refined_count += 1

        await self._db.execute(
            "INSERT INTO adaptation_log (adaptation_type, trigger, previous_strategy, new_strategy, outcome, success) "  # noqa: E501
            "VALUES (?, ?, ?, ?, ?, ?)",
            ("refinement", f"Refined {refined_count} strategies", "", "", "completed", 1),
        )
        await self._db.commit()

        return {
            "refined": True,
            "refined_count": refined_count,
            "changes": changes,
            "timestamp": time.time(),
        }

    async def _generate_alternative(self, strategy: dict[str, Any]) -> str | None:
        current = strategy["strategy"]
        alternatives = [
            f"Try alternative: {current}",
            f"Modified approach based on {current}",
        ]
        return alternatives[0] if alternatives else None

    async def adapt_to_failure(
        self, task_type: str, failed_strategy: str, error: str
    ) -> dict[str, Any] | None:
        if not self._gate.is_enabled:
            return None
        new_strategy = f"After '{failed_strategy}' failed with '{error}', try alternative approach"
        strategy_id = await self._store.save_strategy(task_type, new_strategy)
        return {"strategy_id": strategy_id, "new_strategy": new_strategy}
