from collections.abc import Callable
from typing import Any

import numpy as np

from src.voice.capture import AudioCapture
from src.voice.emotion import EmotionalStateAnalyzer
from src.voice.listener import WakeWordListener
from src.voice.noise import NoiseReducer
from src.voice.stt import SpeechToText
from src.voice.tts import TextToSpeech
from src.voice.vad import VoiceActivityDetector


class VoicePipeline:
    def __init__(self, config: Any) -> None:
        self._config = config
        self._vad = VoiceActivityDetector(
            threshold=config.vad_threshold,
            sample_rate=config.sample_rate,
        )
        self._capture = AudioCapture(
            sample_rate=config.sample_rate,
            channels=config.channels,
            chunk_duration_ms=config.chunk_duration_ms,
            input_device=config.input_device,
        )
        self._noise = (
            NoiseReducer(
                model_name=config.noise_model,
                sample_rate=config.sample_rate,
            )
            if config.noise_reduction
            else None
        )
        self._listener = WakeWordListener(
            wake_word=config.wake_word,
            confidence_threshold=config.wake_confidence,
            sample_rate=config.sample_rate,
        )
        self._stt = SpeechToText(
            model_name=config.stt_model,
            sample_rate=config.sample_rate,
        )
        self._tts = TextToSpeech(
            model_name=config.tts_model,
        )
        self._emotion = EmotionalStateAnalyzer()
        self._running = False
        self._on_command: Callable[..., Any] | None = None
        self._on_wake: Callable[..., Any] | None = None
        self._last_emotion: dict[str, Any] | None = None

    async def initialize(self) -> None:
        await self._vad.initialize()
        await self._capture.initialize()
        if self._noise:
            await self._noise.initialize()
        await self._listener.initialize()
        await self._stt.initialize()
        await self._tts.initialize()
        if self._config.pre_fetch_context:
            await self._tts.pre_warm()

    def on_command(self, callback: Callable[..., Any]) -> None:
        self._on_command = callback

    def on_wake(self, callback: Callable[..., Any]) -> None:
        self._on_wake = callback

    async def start(self) -> None:
        self._running = True
        await self._capture.start_stream()

    async def listen_for_wake_word(self):  # type: ignore[no-untyped-def]
        while self._running:
            chunk = await self._capture.read_chunk()
            if chunk is None:
                continue
            confidence = await self._listener.process_audio(chunk)
            if confidence >= self._config.wake_confidence:
                if self._on_wake:
                    await self._on_wake(confidence)
                await self._handle_command()
                return True
        return False

    async def _handle_command(self) -> None:
        audio = await self._capture.record_duration(self._config.listen_timeout_seconds)
        if self._noise:
            audio = self._noise.reduce_noise(audio)
        segments = self._vad.detect_voice_activity(audio)
        if not segments:
            return
        start_sample, end_sample = segments[0]
        speech_audio = audio[start_sample:end_sample]
        if len(speech_audio) < self._config.sample_rate * 0.3:
            return
        result = await self._stt.transcribe(speech_audio)
        text = result.get("text", "").strip()
        if text:
            self._last_emotion = self._emotion.analyze(text, speech_audio)
            if self._on_command:
                await self._on_command(text)

    async def synthesize(self, text: str) -> np.ndarray:
        return await self._tts.speak(text)

    async def speak(self, text: str) -> None:
        audio = await self.synthesize(text)
        try:
            import sounddevice as sd  # type: ignore[import-untyped]

            sd.play(audio, self._tts.sample_rate)
            sd.wait()
        except Exception:
            pass

    async def speak_to_file(self, text: str, filepath: str) -> str:
        return await self._tts.speak_to_file(text, filepath)

    async def shutdown(self) -> None:
        self._running = False
        await self._capture.shutdown()

    @property
    def is_running(self) -> bool:
        return self._running

    @property
    def last_emotion(self) -> dict[str, Any] | None:
        return self._last_emotion
