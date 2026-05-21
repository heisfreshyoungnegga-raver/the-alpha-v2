import asyncio
from typing import Any

import numpy as np


class AudioCapture:
    def __init__(
        self,
        sample_rate: int = 16000,
        channels: int = 1,
        chunk_duration_ms: int = 100,
        input_device: int | None = None,
    ) -> None:
        self._sample_rate = sample_rate
        self._channels = channels
        self._chunk_size = int(sample_rate * chunk_duration_ms / 1000)
        self._input_device = input_device
        self._running = False
        self._stream = None
        self._audio_queue: asyncio.Queue[Any] = asyncio.Queue[Any]()

    async def initialize(self) -> None:
        self._running = True

    async def start_stream(self) -> None:
        try:
            import sounddevice as sd  # type: ignore[import-untyped]

            def callback(indata: Any, _frames: Any, _time_info: Any, _status: Any) -> None:
                if self._running:
                    chunk = indata.copy()
                    self._audio_queue.put_nowait(chunk)

            self._stream = sd.InputStream(
                samplerate=self._sample_rate,
                channels=self._channels,
                blocksize=self._chunk_size,
                device=self._input_device,
                callback=callback,
            )
            assert self._stream is not None
            self._stream.start()  # type: ignore[unreachable]
        except Exception as e:
            raise RuntimeError(f"Failed to start audio stream: {e}") from e

    async def read_chunk(self, timeout: float = 1.0) -> np.ndarray | None:
        try:
            chunk = await asyncio.wait_for(self._audio_queue.get(), timeout=timeout)
            return chunk  # type: ignore[no-any-return]
        except TimeoutError:
            return None

    async def record_duration(self, duration_seconds: float) -> np.ndarray:
        chunks = []
        samples_needed = int(self._sample_rate * duration_seconds)
        collected = 0
        while collected < samples_needed:
            chunk = await self.read_chunk(timeout=0.5)
            if chunk is not None:
                chunks.append(chunk)
                collected += len(chunk)
        if chunks:
            return np.concatenate(chunks)[:samples_needed]
        return np.zeros(samples_needed, dtype=np.float32)

    def stop_stream(self) -> None:
        if self._stream:
            self._stream.stop()  # type: ignore[unreachable]
            self._stream.close()
            self._stream = None

    async def shutdown(self) -> None:
        self._running = False
        self.stop_stream()

    @property
    def sample_rate(self) -> int:
        return self._sample_rate

    @property
    def channels(self) -> int:
        return self._channels
