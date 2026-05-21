import re
from typing import Any

INTENT_PATTERNS: dict[str, list[str]] = {
    "open_app": [r"open\s+(.+)"],
    "close_app": [r"close\s+(.+)"],
    "click": [r"click\s+(?:on\s+)?(.+)", r"press\s+(.+)"],
    "type_text": [r"type\s+(.+)"],
    "scroll": [r"scroll\s+(up|down|left|right)"],
    "search": [r"search\s+(?:for\s+)?(.+)"],
    "browse": [r"(?:go\s+to|navigate\s+to|open\s+url)\s+(.+)"],
    "screenshot": [r"(?:take\s+)?screenshot"],
    "volume_up": [r"volume\s+up"],
    "volume_down": [r"volume\s+down"],
    "mute": [r"mute"],
    "shutdown": [r"shutdown|power\s+off"],
    "lock": [r"lock\s+(?:computer|screen|pc)"],
    "sleep": [r"sleep|go\s+to\s+sleep"],
    "what_time": [r"what(?:\'s| is) the time"],
    "what_date": [r"what(?:\'s| is) the date"],
    "remember": [r"remember\s+(.+)"],
    "recall": [r"what(?:\'s| is| did) (?:my|i) (.+)"],
    "help": [r"help|what can you do"],
    "guide": [r"guide\s+me\s+(?:through\s+)?(.+)"],
    "switch_model": [r"switch\s+(?:to\s+)?(?:model\s+)?(.+)"],
    "cancel": [r"cancel|stop|nevermind"],
    "confirm": [r"yes|confirm|proceed"],
    "deny": [r"no|deny|reject|cancel"],
    "kids_mode": [r"kids?\s+mode"],
}


class IntentParser:
    def __init__(self) -> None:
        self._compiled: dict[str, re.Pattern[Any]] = {}

    async def parse(self, text: str) -> dict[str, Any]:
        text = text.strip().lower()
        for intent, patterns in INTENT_PATTERNS.items():
            for pattern in patterns:
                match = re.search(pattern, text)
                if match:
                    groups = match.groups()
                    return {
                        "intent": intent,
                        "confidence": 1.0,
                        "params": {"target": groups[0]} if groups else {},
                        "raw": text,
                    }
        return {"intent": "unknown", "confidence": 0.0, "params": {}, "raw": text}

    async def extract_entities(self, text: str) -> dict[str, Any]:
        entities = {}
        app_match = re.search(
            r"(notepad|calculator|chrome|firefox|edge|explorer|terminal|cmd|settings|word|excel)",
            text.lower(),
        )
        if app_match:
            entities["app"] = app_match.group(1)
        url_match = re.search(r"https?://[^\s]+", text)
        if url_match:
            entities["url"] = url_match.group(0)
        num_match = re.search(r"\d+", text)
        if num_match:
            entities["number"] = int(num_match.group(0))
        return entities

    async def classify(self, text: str) -> dict[str, Any]:
        parsed = await self.parse(text)
        entities = await self.extract_entities(text)
        parsed["entities"] = entities
        return parsed
