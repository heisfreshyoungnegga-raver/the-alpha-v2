import asyncio
from pathlib import Path
from typing import Any

import aiosqlite


class Database:
    def __init__(self, db_path: str | Path) -> None:
        self._path = Path(db_path).expanduser().resolve()
        self._conn: aiosqlite.Connection | None = None
        self._lock = asyncio.Lock()

    async def connect(self) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = await aiosqlite.connect(str(self._path))
        self._conn.row_factory = aiosqlite.Row
        await self._conn.execute("PRAGMA journal_mode=WAL")
        await self._conn.execute("PRAGMA foreign_keys=ON")
        await self._conn.execute("PRAGMA busy_timeout=5000")

    async def disconnect(self) -> None:
        if self._conn:
            await self._conn.close()

    async def migrate(self) -> None:
        async with self._lock:
            await self._create_tables()

    async def _create_tables(self) -> None:
        statements = [
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                display_name TEXT,
                identity_tier TEXT NOT NULL DEFAULT 'STANDARD',
                voice_embedding BLOB,
                is_enrolled INTEGER NOT NULL DEFAULT 0,
                is_active INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL DEFAULT (datetime('now')),
                updated_at TEXT NOT NULL DEFAULT (datetime('now')),
                last_seen_at TEXT
            )""",
            """
            CREATE TABLE IF NOT EXISTS relay_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT UNIQUE NOT NULL,
                user_id INTEGER REFERENCES users(id),
                status TEXT NOT NULL DEFAULT 'active',
                model TEXT NOT NULL,
                provider TEXT NOT NULL,
                started_at TEXT NOT NULL DEFAULT (datetime('now')),
                ended_at TEXT,
                message_count INTEGER NOT NULL DEFAULT 0,
                token_count INTEGER NOT NULL DEFAULT 0,
                metadata TEXT
            )""",
            """
            CREATE TABLE IF NOT EXISTS relay_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL REFERENCES relay_sessions(session_id),
                role TEXT NOT NULL CHECK(role IN ('user','assistant','system','tool')),
                content TEXT NOT NULL,
                encrypted INTEGER NOT NULL DEFAULT 1,
                tokens INTEGER NOT NULL DEFAULT 0,
                model TEXT,
                latency_ms INTEGER,
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            )""",
            """
            CREATE TABLE IF NOT EXISTS relay_switch_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT REFERENCES relay_sessions(session_id),
                from_model TEXT NOT NULL,
                to_model TEXT NOT NULL,
                from_provider TEXT NOT NULL,
                to_provider TEXT NOT NULL,
                reason TEXT NOT NULL,
                switched_at TEXT NOT NULL DEFAULT (datetime('now'))
            )""",
            """
            CREATE TABLE IF NOT EXISTS relay_session_summaries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT UNIQUE NOT NULL REFERENCES relay_sessions(session_id),
                summary TEXT NOT NULL,
                key_topics TEXT,
                action_items TEXT,
                generated_at TEXT NOT NULL DEFAULT (datetime('now'))
            )""",
            """
            CREATE TABLE IF NOT EXISTS knowledge (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                key TEXT UNIQUE NOT NULL,
                value TEXT NOT NULL,
                source TEXT NOT NULL DEFAULT 'manual',
                confidence REAL NOT NULL DEFAULT 1.0,
                encrypted INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT (datetime('now')),
                updated_at TEXT NOT NULL DEFAULT (datetime('now'))
            )""",
            """
            CREATE TABLE IF NOT EXISTS command_auth_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER REFERENCES users(id),
                command TEXT NOT NULL,
                action TEXT NOT NULL,
                tier_required TEXT NOT NULL,
                tier_actual TEXT NOT NULL,
                allowed INTEGER NOT NULL,
                reason TEXT,
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            )""",
            """
            CREATE TABLE IF NOT EXISTS forensic_captures (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                capture_type TEXT NOT NULL
                    CHECK(capture_type IN ('screenshot','audio','log','state')),
                file_path TEXT NOT NULL,
                sha256 TEXT NOT NULL,
                size_bytes INTEGER NOT NULL,
                trigger_event TEXT,
                user_id INTEGER REFERENCES users(id),
                captured_at TEXT NOT NULL DEFAULT (datetime('now'))
            )""",
            """
            CREATE TABLE IF NOT EXISTS security_state (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                state_key TEXT UNIQUE NOT NULL,
                state_value TEXT NOT NULL,
                updated_at TEXT NOT NULL DEFAULT (datetime('now'))
            )""",
            """
            CREATE TABLE IF NOT EXISTS system_state_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                component TEXT NOT NULL,
                state TEXT NOT NULL,
                previous_state TEXT,
                message TEXT,
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            )""",
            """
            CREATE TABLE IF NOT EXISTS strategy_memory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_type TEXT NOT NULL,
                strategy TEXT NOT NULL,
                success_rate REAL NOT NULL DEFAULT 0.0,
                total_attempts INTEGER NOT NULL DEFAULT 0,
                successful_attempts INTEGER NOT NULL DEFAULT 0,
                last_used_at TEXT,
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            )""",
            """
            CREATE TABLE IF NOT EXISTS mental_models (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER REFERENCES users(id),
                model_name TEXT NOT NULL,
                model_version INTEGER NOT NULL DEFAULT 1,
                state TEXT NOT NULL DEFAULT 'novice'
                    CHECK(state IN ('novice','apprentice','practitioner','expert','master')),
                confidence REAL NOT NULL DEFAULT 0.0,
                data TEXT,
                created_at TEXT NOT NULL DEFAULT (datetime('now')),
                updated_at TEXT NOT NULL DEFAULT (datetime('now'))
            )""",
            """
            CREATE TABLE IF NOT EXISTS failure_patterns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pattern_hash TEXT UNIQUE NOT NULL,
                pattern TEXT NOT NULL,
                frequency INTEGER NOT NULL DEFAULT 1,
                last_seen_at TEXT NOT NULL DEFAULT (datetime('now')),
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            )""",
            """
            CREATE TABLE IF NOT EXISTS adaptation_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                adaptation_type TEXT NOT NULL,
                trigger TEXT NOT NULL,
                previous_strategy TEXT,
                new_strategy TEXT,
                outcome TEXT,
                success INTEGER,
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            )""",
            """
            CREATE TABLE IF NOT EXISTS storage_cleanup_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cleanup_type TEXT NOT NULL,
                items_removed INTEGER NOT NULL DEFAULT 0,
                space_freed_bytes INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            )""",
            """
            CREATE INDEX IF NOT EXISTS idx_relay_messages_session ON relay_messages(session_id)
            """,
            """
            CREATE INDEX IF NOT EXISTS idx_relay_switch_log_session ON relay_switch_log(session_id)
            """,
            """
            CREATE INDEX IF NOT EXISTS idx_forensic_captures_type ON forensic_captures(capture_type)
            """,
            """
            CREATE INDEX IF NOT EXISTS idx_mental_models_user ON mental_models(user_id)
            """,
            """
            CREATE INDEX IF NOT EXISTS idx_strategy_memory_type ON strategy_memory(task_type)
            """,
            """
            CREATE INDEX IF NOT EXISTS idx_command_auth_log_user ON command_auth_log(user_id)
            """,
            """
            CREATE INDEX IF NOT EXISTS idx_failure_patterns_hash ON failure_patterns(pattern_hash)
            """,
        ]
        assert self._conn is not None
        for stmt in statements:
            await self._conn.execute(stmt)
        await self._conn.commit()

    async def execute(self, sql: str, params: tuple[Any, ...] = ()) -> aiosqlite.Cursor:
        if not self._conn:
            raise RuntimeError("Database not connected")
        return await self._conn.execute(sql, params)

    async def executemany(self, sql: str, params: list[tuple[Any, ...]]) -> aiosqlite.Cursor:
        if not self._conn:
            raise RuntimeError("Database not connected")
        return await self._conn.executemany(sql, params)

    async def fetchone(self, sql: str, params: tuple[Any, ...] = ()) -> dict[str, Any] | None:
        cursor = await self.execute(sql, params)
        row = await cursor.fetchone()
        return dict[str, Any](row) if row else None

    async def fetchall(self, sql: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
        cursor = await self.execute(sql, params)
        rows = await cursor.fetchall()
        return [dict[str, Any](row) for row in rows]

    async def commit(self) -> None:
        if self._conn:
            await self._conn.commit()

    async def rollback(self) -> None:
        if self._conn:
            await self._conn.commit()

    @property
    def path(self) -> Path:
        return self._path

    async def table_exists(self, table_name: str) -> bool:
        row = await self.fetchone(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
            (table_name,),
        )
        return row is not None

    async def vacuum(self) -> None:
        if self._conn:
            await self._conn.execute("VACUUM")
            await self._conn.commit()

    async def get_db_size(self) -> int:
        return self._path.stat().st_size if self._path.exists() else 0
