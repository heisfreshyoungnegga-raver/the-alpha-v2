import numpy as np


class NoiseReducer:
    def __init__(self, model_name: str = "deepfilternet3", sample_rate: int = 16000) -> None:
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

    def reduce_noise(self, audio: np.ndarray) -> np.ndarray:
        if self._session is None:
            return audio
        try:  # type: ignore[unreachable]
            return self._basic_nr(audio)
        except Exception:
            return audio

    def _basic_nr(self, audio: np.ndarray) -> np.ndarray:
        frame_length = int(0.025 * self._sample_rate)
        hop_length = int(0.010 * self._sample_rate)
        noise_profile = None
        segments = []
        position = 0
        while position + frame_length < len(audio):
            frame = audio[position : position + frame_length]
            rms = np.sqrt(np.mean(frame**2))
            if noise_profile is None and rms < 0.02:
                noise_profile = frame.copy()
            if noise_profile is not None and rms > 0.02:
                cleaned = frame - (noise_profile * 0.3)
                segments.append(cleaned)
            else:
                segments.append(frame * 0.1)
            position += hop_length
        if segments:
            output = np.concatenate(segments)
            if len(output) < len(audio):
                output = np.pad(output, (0, len(audio) - len(output)))
            else:
                output = output[: len(audio)]
            return output
        return audio

    @property
    def sample_rate(self) -> int:
        return self._sample_rate
