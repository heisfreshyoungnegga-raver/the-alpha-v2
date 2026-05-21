from src.core.config import AlphaConfig
from src.core.database import Database
from src.core.event_bus import EventBus
from src.core.logger import AlphaLogger

config: AlphaConfig | None = None
database: Database | None = None
event_bus: EventBus | None = None
logger: AlphaLogger | None = None
