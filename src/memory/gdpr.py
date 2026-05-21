import time
from typing import Any


class GDPRManager:
    def __init__(self, db: Any, mem0_client: Any, graphiti_client: Any) -> None:
        self._db = db
        self._mem0 = mem0_client
        self._graphiti = graphiti_client

    async def delete_user_data(self, user_id: str) -> dict[str, Any]:
        results = {}

        try:
            await self._mem0.delete_all(user_id)
            results["mem0"] = "deleted"
        except Exception as e:
            results["mem0"] = f"error: {e}"

        try:
            await self._graphiti.clear()
            results["graphiti"] = "deleted"
        except Exception as e:
            results["graphiti"] = f"error: {e}"

        try:
            sessions = await self._db.fetchall(
                "SELECT session_id FROM relay_sessions WHERE user_id=?",
                (user_id,),
            )
            for session in sessions:
                sid = session["session_id"]
                await self._db.execute("DELETE FROM relay_messages WHERE session_id=?", (sid,))
                await self._db.execute("DELETE FROM relay_switch_log WHERE session_id=?", (sid,))
                await self._db.execute(
                    "DELETE FROM relay_session_summaries WHERE session_id=?", (sid,)
                )
            await self._db.execute("DELETE FROM relay_sessions WHERE user_id=?", (user_id,))
            await self._db.execute("DELETE FROM command_auth_log WHERE user_id=?", (user_id,))
            await self._db.execute("DELETE FROM mental_models WHERE user_id=?", (user_id,))
            await self._db.execute(
                "DELETE FROM users WHERE id=?", (user_id,) if user_id.isdigit() else ()
            )
            await self._db.commit()
            results["database"] = "deleted"
        except Exception as e:
            results["database"] = f"error: {e}"

        try:
            await self._db.execute(
                "DELETE FROM knowledge WHERE source=?",
                ("user",),
            )
            await self._db.commit()
        except Exception:
            pass

        return {
            "success": True,
            "deleted_at": time.time(),
            "user_id": user_id,
            "details": results,
        }

    async def export_user_data(self, user_id: str) -> dict[str, Any]:
        data = {
            "exported_at": time.time(),
            "user_id": user_id,
            "sessions": [],
            "messages": [],
            "commands": [],
        }
        try:
            sessions = await self._db.fetchall(
                "SELECT * FROM relay_sessions WHERE user_id=?",
                (user_id,),
            )
            for session in sessions:
                sid = session["session_id"]
                messages = await self._db.fetchall(
                    "SELECT role, content, created_at FROM relay_messages WHERE session_id=? ORDER BY id",  # noqa: E501
                    (sid,),
                )
                data["sessions"].append(dict[str, Any](session))  # type: ignore[attr-defined]
                data["messages"].extend(dict[str, Any](m) for m in messages)  # type: ignore[attr-defined]
        except Exception:
            pass
        return data
