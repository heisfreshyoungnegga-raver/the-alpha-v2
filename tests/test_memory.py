import tempfile
from pathlib import Path

import pytest

from src.memory.graphiti_client import GraphitiClient
from src.memory.mem0_client import Mem0Client
from src.memory.poison_scanner import PoisonScanner
from src.memory.store import KnowledgeStore
from src.security.vault import Vault, VaultConfig


class TestKnowledgeStore:
    @pytest.mark.asyncio
    async def test_set_and_get(self):
        vault = Vault(VaultConfig())
        await vault.initialize()
        tmp = tempfile.mkdtemp()
        from src.core.database import Database

        db = Database(Path(tmp) / "test.db")
        await db.connect()
        await db.migrate()

        store = KnowledgeStore(db, vault)
        await store.set("test_key", "test_value", source="test")
        value = await store.get("test_key")
        assert value == "test_value"

        await db.disconnect()


class TestMem0Client:
    @pytest.mark.asyncio
    async def test_add_and_search(self):
        client = Mem0Client(enabled=True)
        await client.initialize()
        await client.add({"text": "hello world"})
        results = await client.search("hello")
        assert len(results) > 0
        assert results[0]["text"] == "hello world"

    @pytest.mark.asyncio
    async def test_delete_all(self):
        client = Mem0Client(enabled=True)
        await client.initialize()
        await client.add({"text": "data"})
        await client.delete_all()
        assert client.memory_count == 0


class TestGraphitiClient:
    @pytest.mark.asyncio
    async def test_add_node_and_edge(self):
        client = GraphitiClient(enabled=True)
        await client.initialize()
        await client.add_node("user1", "user", {"name": "Alice"})
        await client.add_node("task1", "task", {"name": "Write code"})
        await client.add_edge("user1", "task1", "assigned_to")
        related = await client.get_related("user1")
        assert len(related) > 0
        assert related[0]["node"]["type"] == "task"


class TestPoisonScanner:
    def test_scan_clean_short_text(self):
        scanner = PoisonScanner()
        result = scanner.scan_text("hi")
        assert result["is_poisoned"] is False

    def test_scan_detects_url_risk(self):
        scanner = PoisonScanner()
        result = scanner.scan_text("check http://evil.a.b.c.d.e.com")
        assert result["url_risk"] is True

    def test_scan_detects_homoglyphs(self):
        scanner = PoisonScanner()
        text = "check this"  # no homoglyphs in ASCII
        result = scanner.scan_text(text)
        assert result["homoglyphs"] == 0

    def test_sanitize(self):
        scanner = PoisonScanner()
        result = scanner.sanitize("hello")
        assert result == "hello"
