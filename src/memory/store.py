from typing import Any


class KnowledgeStore:
    def __init__(self, db: Any, vault: Any) -> None:
        self._db = db
        self._vault = vault

    async def set(
        self,
        key: str,
        value: str,
        source: str = "manual",
        confidence: float = 1.0,
        encrypt: bool = False,
    ) -> None:
        content = self._vault.encrypt(value) if encrypt else value
        await self._db.execute(
            "INSERT OR REPLACE INTO knowledge (key, value, source, confidence, encrypted) VALUES (?, ?, ?, ?, ?)",  # noqa: E501
            (key, content, source, confidence, 1 if encrypt else 0),
        )
        await self._db.commit()

    async def get(self, key: str) -> str | None:
        row = await self._db.fetchone("SELECT value, encrypted FROM knowledge WHERE key=?", (key,))
        if not row:
            return None
        if row["encrypted"]:
            return self._vault.decrypt(row["value"])  # type: ignore[no-any-return]
        return row["value"]  # type: ignore[no-any-return]

    async def delete(self, key: str) -> bool:
        await self._db.execute("DELETE FROM knowledge WHERE key=?", (key,))
        await self._db.commit()
        return True

    async def search(self, query: str, limit: int = 10) -> list[dict[str, Any]]:
        rows = await self._db.fetchall(
            "SELECT key, value, source, confidence, created_at FROM knowledge "
            "WHERE key LIKE ? OR value LIKE ? ORDER BY confidence DESC LIMIT ?",
            (f"%{query}%", f"%{query}%", limit),
        )
        return [
            {
                "key": r["key"],
                "value": self._vault.decrypt(r["value"]) if r.get("encrypted") else r["value"],
                "source": r["source"],
                "confidence": r["confidence"],
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    async def list_all(self, limit: int = 50) -> list[dict[str, Any]]:
        rows = await self._db.fetchall(
            "SELECT key, source, confidence, created_at FROM knowledge ORDER BY updated_at DESC LIMIT ?",  # noqa: E501
            (limit,),
        )
        return rows  # type: ignore[no-any-return]
