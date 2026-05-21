import time
from typing import Any


class SessionBundle:
    def __init__(self, db: Any) -> None:
        self._db = db

    async def create_bundle(self, session_id: str) -> dict[str, Any]:
        session = await self._db.fetchone(
            "SELECT * FROM relay_sessions WHERE session_id=?",
            (session_id,),
        )
        messages = await self._db.fetchall(
            "SELECT * FROM relay_messages WHERE session_id=? ORDER BY id ASC",
            (session_id,),
        )
        switches = await self._db.fetchall(
            "SELECT * FROM relay_switch_log WHERE session_id=? ORDER BY id ASC",
            (session_id,),
        )
        summary = await self._db.fetchone(
            "SELECT * FROM relay_session_summaries WHERE session_id=?",
            (session_id,),
        )

        return {
            "session": session,
            "messages": messages,
            "switches": switches,
            "summary": summary,
            "bundled_at": time.time(),
        }

    async def create_summary(
        self, session_id: str, summary_text: str, key_topics: str = "", action_items: str = ""
    ) -> None:
        await self._db.execute(
            "INSERT OR REPLACE INTO relay_session_summaries "
            "(session_id, summary, key_topics, action_items) VALUES (?, ?, ?, ?)",
            (session_id, summary_text, key_topics, action_items),
        )
        await self._db.commit()

    async def list_sessions(self, limit: int = 20) -> list[dict[str, Any]]:
        return await self._db.fetchall(  # type: ignore[no-any-return]
            "SELECT * FROM relay_sessions ORDER BY started_at DESC LIMIT ?",
            (limit,),
        )
