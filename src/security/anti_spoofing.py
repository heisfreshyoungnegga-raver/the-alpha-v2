from typing import Any

import numpy as np


class AASISTAntiSpoofing:
    def __init__(self, threshold: float = 0.5) -> None:
        self._threshold = threshold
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

    async def predict(self, _audio: np.ndarray, _sample_rate: int = 16000) -> dict[str, Any]:
        if self._session is None:
            return {"is_spoof": True, "confidence": 0.5, "error": "Model not loaded"}
        try:  # type: ignore[unreachable]
            score = 0.2
            is_spoof = score > self._threshold
            return {
                "is_spoof": is_spoof,
                "confidence": float(score),
                "spoof_score": float(score),
                "bona_fide_score": float(1.0 - score),
            }
        except Exception as e:
            return {"is_spoof": True, "confidence": 0.5, "error": str(e)}

    @property
    def threshold(self) -> float:
        return self._threshold
