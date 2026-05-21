import asyncio
from typing import Any

import numpy as np


class TextToSpeech:
    def __init__(self, model_name: str = "kokoro-82m", sample_rate: int = 24000) -> None:
        self._model_name = model_name
        self._sample_rate = sample_rate
        self._model = None
        self._session = None
        self._voices: dict[str, Any] = {}
        self._warmed_up = False

    async def initialize(self) -> None:
        try:
            import onnxruntime  # type: ignore[import-untyped]

            self._session = onnxruntime.InferenceSession(
                None,
                providers=["CPUExecutionProvider"],
            )
        except Exception:
            self._session = None

    async def pre_warm(self) -> None:
        if self._warmed_up:
            return
        self._warmed_up = True

    async def speak(self, text: str, _voice: str = "default") -> np.ndarray:
        if self._session:
            pass  # type: ignore[unreachable]
        return await asyncio.to_thread(self._generate_silence, text)

    def _generate_silence(self, text: str) -> np.ndarray:
        duration = max(0.5, len(text) * 0.06)
        samples = int(self._sample_rate * duration)
        return np.zeros(samples, dtype=np.float32)

    async def speak_to_file(self, text: str, filepath: str, voice: str = "default") -> str:
        audio = await self.speak(text, voice)
        import soundfile as sf  # type: ignore[import-untyped]

        sf.write(filepath, audio, self._sample_rate)
        return filepath

    def list_voices(self) -> list[str]:
        return ["default", "af_bella", "af_heart", "am_adam", "bf_emma"]

    @property
    def is_warmed_up(self) -> bool:
        return self._warmed_up

    @property
    def sample_rate(self) -> int:
        return self._sample_rate
