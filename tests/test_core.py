import asyncio
import tempfile
from pathlib import Path

import pytest

from src.core.config import AlphaConfig
from src.core.event_bus import EventBus


class TestConfig:
    def test_default_config_loads(self):
        cfg = AlphaConfig()
        assert cfg.version == "2.0.0"
        assert cfg.relay.enabled is True
        assert cfg.voice.enabled is True
        assert cfg.security.vault.algorithm == "AES-256-GCM"

    def test_data_path_resolved_correctly(self):
        tmp = tempfile.mkdtemp()
        cfg = AlphaConfig(data_dir=tmp)
        path = cfg.data_path
        assert str(path) == str(Path(tmp).resolve())


class TestEventBus:
    @pytest.mark.asyncio
    async def test_publish_subscribe(self):
        bus = EventBus()
        received = []

        async def handler(**data):
            received.append(data["msg"])

        bus.subscribe("test", handler)
        await bus.start()
        await asyncio.sleep(0.05)
        await bus.publish("test", msg="hello")
        await asyncio.sleep(0.2)
        assert "hello" in received
        await bus.stop()

    @pytest.mark.asyncio
    async def test_multiple_subscribers(self):
        bus = EventBus()
        r1, r2 = [], []

        async def h1(**d):
            r1.append(d["v"])

        async def h2(**d):
            r2.append(d["v"])

        bus.subscribe("multi", h1)
        bus.subscribe("multi", h2)
        await bus.start()
        await asyncio.sleep(0.05)
        await bus.publish("multi", v=42)
        await asyncio.sleep(0.2)
        assert 42 in r1
        assert 42 in r2
        await bus.stop()

    @pytest.mark.asyncio
    async def test_publish_no_subscribers(self):
        bus = EventBus()
        await bus.start()
        await bus.publish("unsubscribed_event", data="test")
        await asyncio.sleep(0.1)
        await bus.stop()

    @pytest.mark.asyncio
    async def test_multiple_events(self):
        bus = EventBus()
        received = []

        async def handler(**d):
            received.append(d["n"])

        bus.subscribe("counter", handler)
        await bus.start()
        await asyncio.sleep(0.05)
        for i in range(5):
            await bus.publish("counter", n=i)
        await asyncio.sleep(0.3)
        assert received == [0, 1, 2, 3, 4]
        await bus.stop()
