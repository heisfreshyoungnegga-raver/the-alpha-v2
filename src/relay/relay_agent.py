import time
import uuid
from typing import Any

from src.relay.bundle import SessionBundle
from src.relay.context_builder import RelayContextBuilder
from src.relay.message_interceptor import MessageInterceptor
from src.relay.state_extractor import StateExtractor
from src.relay.switch_detector import SwitchDetector


class RelayAgent:
    def __init__(
        self,
        config: Any,
        db: Any,
        event_bus: Any,
        vault: Any,
        identity: Any,
        llm_router: Any,
        voice: Any,
        automation: Any,
    ) -> None:
        self._config = config
        self._db = db
        self._event_bus = event_bus
        self._vault = vault
        self._identity = identity
        self._llm_router = llm_router
        self._voice = voice
        self._automation = automation
        self._state_extractor = StateExtractor(config, db, vault)
        self._context_builder = RelayContextBuilder(db, vault)
        self._interceptor = MessageInterceptor(db, vault)
        self._switch_detector = SwitchDetector(config)
        self._bundle = SessionBundle(db)
        self._current_session_id: str | None = None
        self._running = False

    async def initialize(self) -> None:
        self._running = True

    async def create_session(self, username: str = "default") -> str:
        session_id = str(uuid.uuid4())
        row = await self._db.fetchone("SELECT id FROM users WHERE username = ?", (username,))
        user_pk = row["id"] if row else 1
        await self._db.execute(
            "INSERT INTO relay_sessions "
            "(session_id, user_id, status, model, provider) VALUES (?, ?, 'active', ?, ?)",
            (
                session_id,
                user_pk,
                self._llm_router.current_model,
                self._llm_router.current_provider,
            ),
        )
        await self._db.commit()
        self._current_session_id = session_id
        return session_id

    async def process_command(self, text: str, user_id: str = "default") -> dict[str, Any]:
        if not self._current_session_id:
            await self.create_session(user_id)

        start = time.perf_counter()

        assert self._current_session_id is not None
        await self._interceptor.save_message(
            self._current_session_id,
            "user",
            text,
            model=self._llm_router.current_model,
        )

        context = await self._context_builder.build_context(self._current_session_id)

        llm_result = await self._llm_router.generate(
            prompt=text,
            system_prompt=context[0]["content"] if context else "",
        )

        llm_latency = time.perf_counter() - start
        assert self._current_session_id is not None
        await self._interceptor.save_message(
            self._current_session_id,
            "assistant",
            llm_result.get("content", ""),
            model=llm_result.get("model", self._llm_router.current_model),
            latency_ms=int(llm_latency * 1000),
            tokens=llm_result.get("tokens", {}).get("total", 0),
        )

        await self._update_session_count()

        automation_result = None
        if hasattr(self, "_automation") and self._automation:
            from src.ai.intent import IntentParser

            parser = IntentParser()
            parsed = await parser.classify(text)
            if parsed["intent"] not in ("unknown", "help", "what_time", "what_date"):
                automation_result = await self._automation.execute(
                    parsed["intent"],
                    parsed,
                    user_id,
                )

        return {
            "text": llm_result.get("content", ""),
            "model": llm_result.get("model", ""),
            "latency_ms": int(llm_latency * 1000),
            "tokens": llm_result.get("tokens", {}),
            "automation": automation_result,
            "session_id": self._current_session_id,
        }

    async def _update_session_count(self) -> None:
        if self._current_session_id:
            await self._db.execute(
                "UPDATE relay_sessions SET message_count = message_count + 1 WHERE session_id=?",
                (self._current_session_id,),
            )
            await self._db.commit()

    async def close_session(self) -> None:
        if self._current_session_id:
            await self._state_extractor.extract_state(self._current_session_id)
            await self._db.execute(
                "UPDATE relay_sessions SET status='completed', ended_at=datetime('now') "
                "WHERE session_id=?",
                (self._current_session_id,),
            )
            await self._db.commit()
            self._current_session_id = None

    async def get_state(self) -> dict[str, Any]:
        return {
            "running": self._running,
            "current_session": self._current_session_id,
            "current_model": self._llm_router.current_model,
            "current_provider": self._llm_router.current_provider,
            "switch_count": self._switch_detector.switch_count,
        }

    async def shutdown(self) -> None:
        self._running = False
        await self.close_session()
