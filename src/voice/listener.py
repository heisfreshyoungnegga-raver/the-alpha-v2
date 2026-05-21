import asyncio
from collections.abc import Callable
from typing import Any

import numpy as np


class WakeWordListener:
    def __init__(
        self,
        wake_word: str = "hey_alpha",
        confidence_threshold: float = 0.7,
        sample_rate: int = 16000,
    ) -> None:
        self._wake_word = wake_word
        self._confidence_threshold = confidence_threshold
        self._sample_rate = sample_rate
        self._running = False
        self._listeners: list[Callable[..., Any]] = []
        self._model = None

    async def initialize(self) -> None:
        try:
            import onnxruntime  # type: ignore[import-untyped]

            self._model = onnxruntime.InferenceSession(
                None,
                providers=["CPUExecutionProvider"],
            )
        except Exception:
            self._model = None

    def on_wake_word(self, callback: Callable[..., Any]) -> None:
        self._listeners.append(callback)

    async def process_audio(self, audio_chunk: np.ndarray) -> float:
        energy = np.sqrt(np.mean(audio_chunk**2))
        confidence = min(1.0, float(energy * 5))
        return confidence

    async def listen_loop(self, audio_queue: asyncio.Queue[Any]) -> None:
        self._running = True
        while self._running:
            try:
                chunk = await asyncio.wait_for(audio_queue.get(), timeout=1.0)
                confidence = await self.process_audio(chunk)
                if confidence >= self._confidence_threshold:
                    for callback in self._listeners:
                        await callback(confidence)
            except TimeoutError:
                continue
            except Exception:
                raise

    def stop(self) -> None:
        self._running = False

    @property
    def sample_rate(self) -> int:
        return self._sample_rate
