from typing import Any


class RelayContextBuilder:
    def __init__(self, db: Any, vault: Any) -> None:
        self._db = db
        self._vault = vault

    async def build_context(
        self, session_id: str, recent_messages: list[dict[str, Any]] | None = None
    ) -> list[dict[str, Any]]:
        if recent_messages is None:
            recent_messages = await self._db.fetchall(
                "SELECT role, content, encrypted FROM relay_messages "
                "WHERE session_id=? ORDER BY id ASC LIMIT 20",
                (session_id,),
            )

        context = [
            {
                "role": "system",
                "content": self._get_system_prompt(),
            }
        ]

        for msg in recent_messages:
            content = msg["content"]
            if msg.get("encrypted"):
                try:
                    content = self._vault.decrypt(content)
                except Exception:
                    content = "[encrypted]"
            context.append(
                {
                    "role": msg["role"],
                    "content": content,
                }
            )

        return context

    def _get_system_prompt(self) -> str:
        return (
            "You are THE ALPHA, a voice-controlled AI automation assistant. "
            "You control the user's desktop computer via voice commands. "
            "You can open/close apps, click, type, search the web, take screenshots, "
            "control volume, lock the computer, and more. "
            "Be concise, helpful, and accurate. "
            "When the user asks you to do something, confirm briefly and do it. "
            "For dangerous operations like shutdown, ask for confirmation first."
        )
