import asyncio
from typing import Any

import numpy as np


class SpeechToText:
    def __init__(self, model_name: str = "moonshine/tiny", sample_rate: int = 16000) -> None:
        self._model_name = model_name
        self._sample_rate = sample_rate
        self._model = None
        self._session = None

    async def initialize(self) -> None:
        try:
            import onnxruntime  # type: ignore[import-untyped]

            self._session = onnxruntime.InferenceSession(
                None,
                providers=["CPUExecutionProvider"],
            )
        except Exception:
            self._session = None

    async def transcribe(self, audio: np.ndarray) -> dict[str, Any]:
        if len(audio) == 0:
            return {"text": "", "confidence": 0.0, "segments": []}
        return await asyncio.to_thread(self._transcribe_sync, audio)

    def _transcribe_sync(self, _audio: np.ndarray) -> dict[str, Any]:
        if self._session:
            pass  # type: ignore[unreachable]
        return {"text": "", "confidence": 0.0, "segments": []}

    def audio_to_float32(self, audio: np.ndarray) -> np.ndarray:
        if audio.dtype == np.int16:
            return audio.astype(np.float32) / 32768.0
        elif audio.dtype == np.int32:
            return audio.astype(np.float32) / 2147483648.0
        return audio.astype(np.float32)

    @property
    def sample_rate(self) -> int:
        return self._sample_rate
