import re
from typing import Any

HOMOGLYPHS: dict[str, str] = {
    "а": "a",  # noqa: RUF001
    "е": "e",  # noqa: RUF001
    "о": "o",  # noqa: RUF001
    "р": "p",  # noqa: RUF001
    "с": "c",  # noqa: RUF001
    "у": "y",  # noqa: RUF001
    "х": "x",  # noqa: RUF001
    "і": "i",  # noqa: RUF001
    "ј": "j",  # noqa: RUF001
    "ο": "o",  # noqa: RUF001
    "Ａ": "A",  # noqa: RUF001
    "Ｂ": "B",  # noqa: RUF001
    "Ｃ": "C",  # noqa: RUF001
    "Ｅ": "E",  # noqa: RUF001
    "０": "0",  # noqa: RUF001
    "１": "1",  # noqa: RUF001
    "２": "2",  # noqa: RUF001
    "３": "3",  # noqa: RUF001
    "４": "4",  # noqa: RUF001
    "５": "5",  # noqa: RUF001
    "６": "6",  # noqa: RUF001
    "７": "7",  # noqa: RUF001
    "８": "8",  # noqa: RUF001
    "９": "9",  # noqa: RUF001
}


class PoisonScanner:
    def scan_text(self, text: str) -> dict[str, Any]:
        homoglyph_count = self._count_homoglyphs(text)
        gibberish_score = self._gibberish_score(text)
        repeated_pattern = self._repeated_patterns(text)
        url_risk = self._check_urls(text)

        is_poisoned = homoglyph_count > 3 or gibberish_score > 0.6 or repeated_pattern or url_risk

        return {
            "is_poisoned": is_poisoned,
            "homoglyphs": homoglyph_count,
            "gibberish_score": gibberish_score,
            "repeated_patterns": repeated_pattern,
            "url_risk": url_risk,
            "safe": not is_poisoned,
        }

    def _count_homoglyphs(self, text: str) -> int:
        count = 0
        for char in text:
            if char in HOMOGLYPHS:
                count += 1
        return count

    def _gibberish_score(self, text: str) -> float:
        words = text.split()
        if not words:
            return 0.0
        import string

        vowels = set("aeiouy")
        keyboard_rows = [set("qwertyuiop"), set("asdfghjkl"), set("zxcvbnm")]
        gibberish = 0
        total = 0
        for word in words:
            clean = word.strip(string.punctuation).lower()
            if len(clean) < 6:
                continue
            total += 1
            chars = set(clean)
            if (
                (len(clean) >= 10 and len(chars) / len(clean) > 0.95)
                or sum(1 for ch in clean if ch in vowels) == 0
                or any(
                    len(chars & row) == len(chars) for row in keyboard_rows if len(chars & row) >= 5
                )
            ):
                gibberish += 1
        return gibberish / max(1, total)

    def _repeated_patterns(self, text: str) -> bool:
        patterns_to_check = [
            r"(.)\1{5,}",
            r"(.{2,}?)\1{5,}",
            r"(?:[^\w\s]){20,}",
        ]
        return any(re.search(pattern, text) for pattern in patterns_to_check)

    def _check_urls(self, text: str) -> bool:
        urls = re.findall(r"https?://[^\s]+", text)
        for url in urls:
            domain = re.search(r"://([^/]+)", url)
            if domain:
                parts = domain.group(1).split(".")
                if len(parts) > 4:
                    return True
        return False

    def sanitize(self, text: str) -> str:
        result = ""
        for char in text:
            if char in HOMOGLYPHS:
                result += HOMOGLYPHS[char]
            else:
                result += char
        return result
