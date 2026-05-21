import asyncio
import sys

from src.core.config import AlphaConfig
from src.core.database import Database
from src.core.event_bus import get_event_bus
from src.core.logger import AlphaLogger, get_logger
from src.core.preflight import run_preflight
from src.core.startup import AlphaStartup


async def main() -> None:
    log = get_logger("main")

    config = AlphaConfig.load("config.yaml")

    logger = AlphaLogger()
    logger.setup(
        level=config.log_level,
        log_dir=str(config.log_dir) if config.data_dir else None,
        debug=config.debug,
    )

    log.info(f"THE ALPHA v{config.version} starting...")

    if not run_preflight(phase=0):
        log.error("Preflight checks failed")
        sys.exit(1)

    event_bus = get_event_bus()
    await event_bus.start()

    db = Database(config.db_path)
    await db.connect()
    await db.migrate()
    log.info(f"Database ready at {db.path}")

    startup = AlphaStartup(config, db, event_bus, log)
    success = await startup.boot()
    if not success:
        log.error("Startup sequence failed")
        sys.exit(1)

    log.info(f"THE ALPHA v{config.version} is running")

    try:
        await startup.run_forever()
    except KeyboardInterrupt:
        log.info("Shutdown requested")
    finally:
        await event_bus.stop()
        await db.disconnect()
        log.info("Shutdown complete")


if __name__ == "__main__":
    asyncio.run(main())
