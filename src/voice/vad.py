import numpy as np


class VoiceActivityDetector:
    def __init__(self, threshold: float = 0.5, sample_rate: int = 16000) -> None:
        self._threshold = threshold
        self._sample_rate = sample_rate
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

    def is_speech(self, audio_chunk: np.ndarray) -> bool:
        energy = np.sqrt(np.mean(audio_chunk**2))
        return float(energy) > self._threshold

    def detect_voice_activity(self, audio: np.ndarray) -> list[tuple[int, int]]:
        frame_length = int(0.03 * self._sample_rate)
        hop_length = int(0.01 * self._sample_rate)
        segments = []
        in_speech = False
        start = 0

        for i in range(0, len(audio) - frame_length, hop_length):
            frame = audio[i : i + frame_length]
            rms = np.sqrt(np.mean(frame**2))
            if rms > self._threshold and not in_speech:
                in_speech = True
                start = i
            elif rms <= self._threshold and in_speech:
                in_speech = False
                duration = (i - start) / self._sample_rate
                if duration > 0.3:
                    segments.append((start, i))

        if in_speech:
            duration = (len(audio) - start) / self._sample_rate
            if duration > 0.3:
                segments.append((start, len(audio)))

        return segments

    @property
    def sample_rate(self) -> int:
        return self._sample_rate
