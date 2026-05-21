import asyncio
import logging
from typing import Any

from src.ai.llm_router import LLMRouter
from src.api.http import HTTPServer
from src.api.websocket import WebSocketServer
from src.automation.executor import AutomationExecutor
from src.core.config import AlphaConfig
from src.core.database import Database
from src.core.event_bus import (
    EVENT_COMMAND_RECEIVED,
    EVENT_GUIDE_COMPLETED,
    EVENT_GUIDE_STEP,
    EVENT_MODEL_SWITCH,
    EVENT_SECURITY_ALERT,
    EVENT_WAKE_WORD,
    EventBus,
)
from src.relay.relay_agent import RelayAgent
from src.security.identity import IdentityGate
from src.security.vault import Vault
from src.vision.guide.orchestrator import GuideOrchestrator
from src.voice.pipeline import VoicePipeline


class AlphaStartup:
    def __init__(
        self, config: AlphaConfig, db: Database, event_bus: EventBus, log: logging.Logger
    ) -> None:
        self.config = config
        self.db = db
        self.event_bus = event_bus
        self.log = log
        self.vault: Vault | None = None
        self.identity: IdentityGate | None = None
        self.llm_router: LLMRouter | None = None
        self.voice: VoicePipeline | None = None
        self.automation: AutomationExecutor | None = None
        self.relay: RelayAgent | None = None
        self.guide: GuideOrchestrator | None = None
        self.ws_server: WebSocketServer | None = None
        self.http_server: HTTPServer | None = None
        self._ws_task: asyncio.Task[Any] | None = None
        self._http_task: asyncio.Task[Any] | None = None

    @staticmethod
    async def _safe_start(coro: Any, name: str) -> None:
        try:
            await coro
        except BaseException as e:
            logging.warning("%s server failed to start: %s", name, e)

    async def boot(self) -> bool:
        steps = [
            ("init_vault", self._init_vault),
            ("init_identity", self._init_identity),
            ("init_llm", self._init_llm),
            ("init_guide", self._init_guide),
            ("init_voice", self._init_voice),
            ("init_automation", self._init_automation),
            ("init_relay", self._init_relay),
            ("init_api", self._init_api),
            ("start_services", self._start_services),
            ("state_ready", self._set_ready),
        ]
        for name, step_fn in steps:
            self.log.info(f"Boot step: {name}")
            try:
                result = await step_fn()
                if not result:
                    self.log.error(f"Boot step {name} failed")
                    return False
            except Exception as e:
                self.log.exception(f"Boot step {name} crashed: {e}")
                return False
        return True

    async def _init_vault(self) -> bool:
        self.vault = Vault(self.config.security.vault)  # type: ignore[arg-type]
        await self.vault.initialize()
        return True

    async def _init_identity(self) -> bool:
        self.identity = IdentityGate(self.config.security.identity, self.vault)  # type: ignore[arg-type]
        await self.identity.initialize()
        return True

    async def _init_llm(self) -> bool:
        self.llm_router = LLMRouter(self.config.llm)
        await self.llm_router.initialize()
        return True

    async def _init_voice(self) -> bool:
        if not self.config.voice.enabled:
            self.log.info("Voice disabled, skipping")
            return True
        self.voice = VoicePipeline(self.config.voice)
        await self.voice.initialize()
        return True

    async def _init_automation(self) -> bool:
        if not self.config.automation.enabled:
            self.log.info("Automation disabled, skipping")
            return True
        self.automation = AutomationExecutor(self.config.automation, self.identity, self.vault)
        await self.automation.initialize()
        return True

    async def _init_relay(self) -> bool:
        if not self.config.relay.enabled:
            self.log.info("Relay disabled, skipping")
            return True
        if not all([self.vault, self.identity, self.llm_router, self.automation]):
            self.log.error("Relay dependencies not met")
            return False
        self.relay = RelayAgent(
            config=self.config,
            db=self.db,
            event_bus=self.event_bus,
            vault=self.vault,
            identity=self.identity,
            llm_router=self.llm_router,
            voice=self.voice,
            automation=self.automation,
        )
        await self.relay.initialize()
        return True

    async def _init_guide(self) -> bool:
        self.guide = GuideOrchestrator(self.config.vision)
        return True

    async def _init_api(self) -> bool:
        self.ws_server = WebSocketServer(self.config.api)
        self._ws_task = asyncio.create_task(self._safe_start(self.ws_server.start(), "WebSocket"))
        self.http_server = HTTPServer(
            config=self.config.api,
            db=self.db,
            relay_agent=self.relay,
            vault=self.vault,
            identity=self.identity,
            guide_orchestrator=self.guide,
        )
        self._http_task = asyncio.create_task(self._safe_start(self.http_server.start(), "HTTP"))
        return True

    async def _start_services(self) -> bool:
        ws = self.ws_server

        async def _broadcast(event: str, **data: Any) -> None:
            if ws:
                await ws.broadcast(event, dict(data))

        self.event_bus.subscribe(EVENT_WAKE_WORD, lambda **kw: _broadcast("wake_word", **kw))
        self.event_bus.subscribe(EVENT_COMMAND_RECEIVED, lambda **kw: _broadcast("command", **kw))
        self.event_bus.subscribe(EVENT_GUIDE_STEP, lambda **kw: _broadcast("guide_step", **kw))
        self.event_bus.subscribe(
            EVENT_GUIDE_COMPLETED, lambda **kw: _broadcast("guide_completed", **kw)
        )
        self.event_bus.subscribe(EVENT_MODEL_SWITCH, lambda **kw: _broadcast("model_switch", **kw))
        self.event_bus.subscribe(
            EVENT_SECURITY_ALERT, lambda **kw: _broadcast("security_alert", **kw)
        )

        await self.event_bus.publish("system_startup", version=self.config.version)
        return True

    async def _set_ready(self) -> bool:
        self.log.info("THE ALPHA is ready")
        return True

    async def run_forever(self) -> None:
        self.log.info("Entering main loop")
        try:
            while True:
                await asyncio.sleep(1)
        except asyncio.CancelledError:
            await self.shutdown()

    async def shutdown(self) -> None:
        self.log.info("Shutting down...")
        if self.relay:
            await self.relay.shutdown()
        if self.voice:
            await self.voice.shutdown()
        if self.guide:
            self.guide.hide()
        if self.http_server:
            await self.http_server.stop()
        if self.ws_server:
            await self.ws_server.stop()
        if self.llm_router:
            await self.llm_router.shutdown()
        self.log.info("Shutdown complete")
