from typing import Any

import numpy as np


class AudioForensics:
    def __init__(self, watermark_detection: bool = True) -> None:
        self._watermark_detection = watermark_detection

    async def analyze_audio(self, audio: np.ndarray, sample_rate: int = 16000) -> dict[str, Any]:
        result = {
            "duration_seconds": len(audio) / sample_rate,
            "sample_rate": sample_rate,
            "channels": 1,
            "has_watermark": False,
            "spectral_analysis": self._spectral_analysis(audio),
            "noise_floor": float(np.sqrt(np.mean(audio**2))),
        }
        if self._watermark_detection:
            result["watermark_detected"] = await self._detect_watermark(audio)
        return result

    def _spectral_analysis(self, audio: np.ndarray) -> dict[str, Any]:
        if len(audio) < 2:
            return {"mean_frequency": 0.0, "bandwidth": 0.0}
        spectrum = np.abs(np.fft.rfft(audio))
        freqs = np.fft.rfftfreq(len(audio), 1.0 / 16000)
        if len(spectrum) > 0 and np.sum(spectrum) > 0:
            mean_freq = np.sum(freqs * spectrum) / np.sum(spectrum)
        else:
            mean_freq = 0.0
        return {
            "mean_frequency": float(mean_freq),
            "bandwidth": float(np.std(freqs[: len(spectrum)])),
            "peaks": self._find_peaks(spectrum),
        }

    def _find_peaks(self, spectrum: np.ndarray) -> list[dict[str, Any]]:
        if len(spectrum) < 3:
            return []
        peaks = []
        for i in range(1, len(spectrum) - 1):
            if (
                spectrum[i] > spectrum[i - 1]
                and spectrum[i] > spectrum[i + 1]
                and spectrum[i] > np.mean(spectrum) * 2
            ):
                peaks.append({"index": i, "magnitude": float(spectrum[i])})
        return peaks[:10]

    async def _detect_watermark(self, _audio: np.ndarray) -> dict[str, Any]:
        return {"detected": False, "confidence": 0.0, "type": "none"}
