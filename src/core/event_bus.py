import asyncio
import contextlib
import logging
from collections.abc import Callable, Coroutine
from typing import Any

Handler = Callable[..., Coroutine[Any, Any, None]]


class EventBus:
    def __init__(self) -> None:
        self._subscribers: dict[str, list[Handler]] = {}
        self._queue: asyncio.Queue[Any] = asyncio.Queue[Any]()
        self._running = False
        self._task: asyncio.Task[Any] | None = None

    def subscribe(self, event: str, handler: Handler) -> None:
        if event not in self._subscribers:
            self._subscribers[event] = []
        self._subscribers[event].append(handler)

    def unsubscribe(self, event: str, handler: Handler) -> None:
        if event in self._subscribers:
            self._subscribers[event] = [h for h in self._subscribers[event] if h is not handler]

    async def publish(self, event: str, **data: Any) -> None:
        await self._queue.put((event, data))

    async def publish_nowait(self, event: str, **data: Any) -> None:
        try:
            self._queue.put_nowait((event, data))
        except asyncio.QueueFull:
            logging.warning(f"Event bus queue full, dropping event: {event}")

    async def start(self) -> None:
        self._running = True
        self._task = asyncio.create_task(self._dispatch_loop())

    async def stop(self) -> None:
        self._running = False
        if self._task:
            self._task.cancel()
            with contextlib.suppress(asyncio.CancelledError, StopIteration):
                await self._task
            self._task = None

    async def _dispatch_loop(self) -> None:
        while self._running:
            try:
                event, data = await asyncio.wait_for(self._queue.get(), timeout=1.0)
                handlers = self._subscribers.get(event, [])
                if not handlers:
                    continue
                results = await asyncio.gather(
                    *[handler(**data) for handler in handlers],
                    return_exceptions=True,
                )
                for handler, result in zip(handlers, results, strict=False):
                    if isinstance(result, Exception):
                        logging.error(
                            f"Event handler {handler.__name__} failed for {event}: {result}"
                        )
            except TimeoutError:
                continue
            except asyncio.CancelledError:
                break
            except Exception as e:
                logging.error(f"Event bus dispatch error: {e}")


_global_bus: EventBus | None = None


def get_event_bus() -> EventBus:
    global _global_bus
    if _global_bus is None:
        _global_bus = EventBus()
    return _global_bus


# Event constants
EVENT_WAKE_WORD = "wake_word"
EVENT_COMMAND_RECEIVED = "command_received"
EVENT_COMMAND_PARSED = "command_parsed"
EVENT_COMMAND_EXECUTED = "command_executed"
EVENT_TTS_STARTED = "tts_started"
EVENT_TTS_COMPLETED = "tts_completed"
EVENT_AUTOMATION_STARTED = "automation_started"
EVENT_AUTOMATION_COMPLETED = "automation_completed"
EVENT_AUTOMATION_FAILED = "automation_failed"
EVENT_SECURITY_ALERT = "security_alert"
EVENT_LOCKDOWN = "lockdown"
EVENT_MODEL_SWITCH = "model_switch"
EVENT_MEMORY_UPDATED = "memory_updated"
EVENT_ADAPTATION_TRIGGERED = "adaptation_triggered"
EVENT_FORENSIC_CAPTURE = "forensic_capture"
EVENT_HEALTH_CHECK = "health_check"
EVENT_STORAGE_CLEANUP = "storage_cleanup"
EVENT_GUIDE_STEP = "guide_step"
EVENT_GUIDE_COMPLETED = "guide_completed"
