import re
from typing import Any

import numpy as np

FRUSTRATION_KEYWORDS = [
    "why",
    "again",
    "stupid",
    "useless",
    "not working",
    "fix this",
    "damn",
    "error",
    "wrong",
    "failed",
    "what the",
    "come on",
    "seriously",
    "ugh",
    "annoying",
    "stop",
    "quit",
    "enough",
]

CONFUSION_KEYWORDS = [
    "what",
    "huh",
    "how",
    "unclear",
    "confused",
    "don't understand",
    "explain",
    "mean",
    "repeat",
    "again please",
    "what did you say",
    "i don't get",
    "not sure",
]

POSITIVE_KEYWORDS = [
    "great",
    "thanks",
    "good",
    "perfect",
    "awesome",
    "nice",
    "excellent",
    "wonderful",
    "amazing",
    "love it",
    "well done",
]


class EmotionalStateAnalyzer:
    def __init__(self) -> None:
        self._history: list[dict[str, Any]] = []

    def analyze(self, transcript: str, audio_chunk: np.ndarray | None = None) -> dict[str, Any]:
        text_lower = transcript.lower()

        frustration_score = self._score_keywords(text_lower, FRUSTRATION_KEYWORDS)
        confusion_score = self._score_keywords(text_lower, CONFUSION_KEYWORDS)
        positive_score = self._score_keywords(text_lower, POSITIVE_KEYWORDS)

        energy_features = self._analyze_energy(audio_chunk) if audio_chunk is not None else {}

        escalation = 0.0
        if self._history:
            for h in self._history[-3:]:
                if h.get("frustration", 0) > 0.3:
                    escalation += 0.15

        net_frustration = min(1.0, frustration_score + escalation)

        if net_frustration > 0.6:
            dominant = "frustrated"
            confidence = net_frustration
        elif confusion_score > 0.4 and frustration_score < 0.3:
            dominant = "confused"
            confidence = confusion_score
        elif positive_score > 0.5:
            dominant = "positive"
            confidence = positive_score
        elif energy_features.get("energy", 0) > 0.8 and net_frustration > 0.3:
            dominant = "agitated"
            confidence = min(1.0, net_frustration + 0.2)
        else:
            dominant = "neutral"
            confidence = 0.8

        result = {
            "dominant_emotion": dominant,
            "confidence": round(confidence, 2),
            "frustration": round(net_frustration, 2),
            "confusion": round(confusion_score, 2),
            "positivity": round(positive_score, 2),
            "escalation": round(escalation, 2),
            "energy": round(energy_features.get("energy", 0), 2),
        }

        self._history.append(result)
        if len(self._history) > 20:
            self._history.pop(0)

        return result

    def should_interrupt(self, state: dict[str, Any]) -> bool:
        fr = float(state.get("frustration", 0))
        em = str(state.get("dominant_emotion", ""))
        return bool(fr > 0.7 or em == "agitated")

    def get_suggested_tone(self, state: dict[str, Any]) -> str:
        if state["frustration"] > 0.6:
            return "apologetic"
        if state["confusion"] > 0.5:
            return "patient_explanatory"
        if state["positivity"] > 0.5:
            return "enthusiastic"
        return "neutral"

    def _score_keywords(self, text: str, keywords: list[str]) -> float:
        score = 0.0
        matches = 0
        for kw in keywords:
            if re.search(rf"\b{re.escape(kw)}\b", text):
                matches += 1
                score += 0.2
        boost = matches * 0.05
        return min(1.0, score + boost)

    def _analyze_energy(self, audio: np.ndarray) -> dict[str, float]:
        rms = float(np.sqrt(np.mean(audio**2))) if len(audio) > 0 else 0.0
        normalized = min(1.0, rms / 0.3)
        return {"energy": normalized}
