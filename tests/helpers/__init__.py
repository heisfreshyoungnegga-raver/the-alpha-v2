import tempfile
from pathlib import Path

from src.core.config import AlphaConfig
from src.core.database import Database
from src.core.event_bus import EventBus, get_event_bus


async def create_test_config() -> AlphaConfig:
    cfg = AlphaConfig()
    cfg.data_dir = tempfile.mkdtemp(prefix="alpha_test_")
    cfg.debug = True
    cfg.log_level = "DEBUG"
    return cfg


async def create_test_db() -> Database:
    tmp = tempfile.mkdtemp(prefix="alpha_test_")
    db = Database(Path(tmp) / "test.db")
    await db.connect()
    await db.migrate()
    return db


async def create_test_event_bus() -> EventBus:
    bus = get_event_bus()
    await bus.start()
    return bus
