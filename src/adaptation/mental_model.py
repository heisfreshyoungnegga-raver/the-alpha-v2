from typing import Any

MENTAL_STATES = ["novice", "apprentice", "practitioner", "expert", "master"]


class MentalModelTracker:
    def __init__(self, db: Any, gate: Any) -> None:
        self._db = db
        self._gate = gate
        self._graduation_steps = 5

    async def get_model(self, user_id: str, model_name: str) -> dict[str, Any] | None:
        return await self._db.fetchone(  # type: ignore[no-any-return]
            "SELECT * FROM mental_models WHERE user_id=? AND model_name=? ORDER BY version DESC LIMIT 1",  # noqa: E501
            (user_id, model_name),
        )

    async def update_model(
        self, user_id: str, model_name: str, data: dict[str, Any]
    ) -> dict[str, Any]:
        existing = await self.get_model(user_id, model_name)
        if existing:
            new_version = existing["model_version"] + 1
            new_state = self._compute_next_state(
                existing["state"],
                existing["confidence"],
            )
            await self._db.execute(
                "INSERT INTO mental_models (user_id, model_name, model_version, state, confidence, data) "  # noqa: E501
                "VALUES (?, ?, ?, ?, ?, ?)",
                (
                    user_id,
                    model_name,
                    new_version,
                    new_state,
                    data.get("confidence", 0.5),
                    str(data),
                ),
            )
        else:
            await self._db.execute(
                "INSERT INTO mental_models (user_id, model_name, model_version, state, confidence, data) "  # noqa: E501
                "VALUES (?, ?, 1, 'novice', 0.0, ?)",
                (user_id, model_name, str(data)),
            )
        await self._db.commit()

        return await self.get_model(user_id, model_name) or {}

    def _compute_next_state(self, current_state: str, confidence: float) -> str:
        if current_state not in MENTAL_STATES:
            return "novice"
        current_idx = MENTAL_STATES.index(current_state)
        if confidence > 0.8 and current_idx < len(MENTAL_STATES) - 1:
            return MENTAL_STATES[current_idx + 1]
        elif confidence < 0.2 and current_idx > 0:
            return MENTAL_STATES[current_idx - 1]
        return current_state

    async def list_models(self, user_id: str) -> list[dict[str, Any]]:
        return await self._db.fetchall(  # type: ignore[no-any-return]
            "SELECT * FROM mental_models WHERE user_id=? ORDER BY version DESC",
            (user_id,),
        )

    async def get_all_user_models(self) -> list[dict[str, Any]]:
        return await self._db.fetchall(  # type: ignore[no-any-return]
            "SELECT * FROM mental_models WHERE id IN (SELECT MAX(id) FROM mental_models GROUP BY user_id, model_name)"  # noqa: E501
        )
